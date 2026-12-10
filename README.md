# nu40-embassy

Rust [Embassy](https://embassy.dev) on the [NUCODE NU40-DK](https://nucode.gitbook.io/nuseries/dks-1/nu-40-dk) (nRF52840),
flashed over USB through the board's factory UF2 bootloader. No debug probe needed.

> **Not yet run on hardware.** It builds, and the UF2 lands at the expected address, but the app start
> (0x27000) is inferred from the bootloader's default SoftDevice (S140 7.3.0). Check it against your board first.

## Use

```sh
rustup target add thumbv7em-none-eabihf
# double-tap RESET: the board mounts as BARAM-NU40
cargo run --release   # builds, converts to UF2, copies it to BARAM-NU40
```

The four LEDs (P0.13 to P0.16) light in turn.

## How it fits the bootloader

| Flash | Contents |
|---|---|
| `0x00000..0x27000` | MBR + SoftDevice S140, kept by the bootloader (this app does not use it) |
| `0x27000..0xF4000` | this app (`memory.x`) |
| `0xF4000..` | UF2 bootloader |

- **Check your board:** open `INFO_UF2.TXT` on the BARAM-NU40 drive. With S140 6.1.1 the app starts at
  `0x26000` instead. Change `memory.x` and `APP_START` in `tools/uf2.py` together.
- `tools/uf2.py` turns the ELF into UF2 (family `0xADA52840`). It refuses to write outside the app range,
  so a bad link can't overwrite the SoftDevice or the bootloader. Self-check: `python3 tools/uf2.py --test`.
- `--nmagic` in `.cargo/config.toml` stops lld from putting the ELF headers in a loadable segment below
  the app. Without it the UF2 would write to `0x20000`.

## Pins (NU40-DK)

LEDs P0.13 to P0.16 (active high). Buttons P0.11, P0.12, P0.24, P0.25 (active low). UART1: TX P1.02, RX P1.01.

## License

Licensed under either of [Apache License, Version 2.0](LICENSE-APACHE) or [MIT license](LICENSE-MIT) at your option.
