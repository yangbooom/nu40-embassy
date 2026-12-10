#!/usr/bin/env python3
"""ELF -> UF2 for the NU40-DK's UF2 bootloader, then copy to the BARAM-NU40 drive if mounted.

Usage: python3 tools/uf2.py <firmware.elf>    (cargo calls this as the runner)
       python3 tools/uf2.py --test            (self-check)
"""
import os, shutil, struct, sys

FAMILY_NRF52840 = 0xADA52840
APP_START = 0x27000   # end of SoftDevice S140 7.3.0; keep in step with memory.x
APP_END = 0xF4000     # UF2 bootloader starts here
VOLUME = "/Volumes/BARAM-NU40"


def elf_segments(data):
    """(address, bytes) for every PT_LOAD segment of a little-endian ELF32, at its load address."""
    if data[:4] != b"\x7fELF" or data[4] != 1 or data[5] != 1:
        raise ValueError("not a little-endian ELF32 file")
    phoff, = struct.unpack_from("<I", data, 28)
    phentsize, phnum = struct.unpack_from("<HH", data, 42)
    for i in range(phnum):
        p_type, p_offset, _vaddr, p_paddr, p_filesz = struct.unpack_from("<5I", data, phoff + i * phentsize)
        if p_type == 1 and p_filesz:
            yield p_paddr, data[p_offset:p_offset + p_filesz]


def to_uf2(segments, family=FAMILY_NRF52840):
    pages = {}
    for addr, chunk in segments:
        if addr < APP_START or addr + len(chunk) > APP_END:
            # Writing below APP_START would clobber the SoftDevice/MBR, above APP_END the bootloader.
            raise ValueError(f"segment 0x{addr:x}+{len(chunk)} outside app flash 0x{APP_START:x}..0x{APP_END:x}")
        for i, b in enumerate(chunk):
            a = addr + i
            pages.setdefault(a & ~0xFF, bytearray(b"\xff" * 256))[a & 0xFF] = b
    out = bytearray()
    for n, base in enumerate(sorted(pages)):
        block = struct.pack("<8I", 0x0A324655, 0x9E5D5157, 0x2000, base, 256, n, len(pages), family)
        out += block + pages[base] + bytes(476 - 256) + struct.pack("<I", 0x0AB16F30)
    return bytes(out)


def main(elf_path):
    with open(elf_path, "rb") as f:
        uf2 = to_uf2(elf_segments(f.read()))
    out_path = os.path.splitext(elf_path)[0] + ".uf2"
    with open(out_path, "wb") as f:
        f.write(uf2)
    print(f"{out_path}: {len(uf2) // 512} blocks")
    if os.path.isdir(VOLUME):
        shutil.copy(out_path, VOLUME)
        print(f"copied to {VOLUME}, the board resets into the new firmware")
    else:
        print(f"{VOLUME} not mounted: double-tap RESET on the NU40, then run again")


def test():
    uf2 = to_uf2([(APP_START, b"\x01\x02"), (APP_START + 0x100, b"\x03")])
    assert len(uf2) == 2 * 512
    magic0, magic1, flags, addr, size, n, total, family = struct.unpack_from("<8I", uf2, 0)
    assert (magic0, magic1, flags, addr, size, n, total, family) == (
        0x0A324655, 0x9E5D5157, 0x2000, APP_START, 256, 0, 2, FAMILY_NRF52840)
    assert uf2[32:35] == b"\x01\x02\xff"
    assert struct.unpack_from("<I", uf2, 508)[0] == 0x0AB16F30
    assert struct.unpack_from("<I", uf2, 512 + 12)[0] == APP_START + 0x100
    for bad in (0x1000, APP_END - 1):
        try:
            to_uf2([(bad, b"\x00\x00")])
            raise AssertionError(f"0x{bad:x} should be refused")
        except ValueError:
            pass
    print("ok")


if __name__ == "__main__":
    if sys.argv[1:] == ["--test"]:
        test()
    elif len(sys.argv) == 2:
        main(sys.argv[1])
    else:
        sys.exit(__doc__)
