/* NU40-DK with its factory UF2 bootloader (Adafruit nRF52 fork).
 *
 * 0x00000 .. APP_START  MBR + SoftDevice S140 (kept by the bootloader, unused by this app)
 * APP_START .. 0xF4000  application
 * 0xF4000 .. 0x100000   UF2 bootloader + its settings
 *
 * APP_START is where the SoftDevice ends: 0x27000 for S140 7.3.0, 0x26000 for 6.1.1.
 * Check INFO_UF2.TXT on the BARAM-NU40 drive and keep APP_START in tools/uf2.py in step.
 */
MEMORY
{
  FLASH : ORIGIN = 0x00027000, LENGTH = 0xF4000 - 0x27000
  RAM   : ORIGIN = 0x20000000, LENGTH = 256K
}
