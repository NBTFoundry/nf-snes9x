# SPDX-License-Identifier: MPL-2.0
"""The tests' own small cartridge (no game is shipped), for the play tests
and the VM run (`make vm-test`):

    cartridge.py OUTPUT.sfc
"""

import struct
import sys


def cartridge() -> bytes:
    """32 KiB LoROM with 2 KiB of battery-backed RAM: writes 0x42 to its
    first byte, then loops."""
    rom = bytearray(0x8000)
    code = bytes([0x78, 0x18, 0xFB,  # SEI; CLC; XCE (native mode)
                  0xA9, 0x42,  # LDA #$42
                  0x8F, 0x00, 0x00, 0x70,  # STA $700000 (cartridge RAM)
                  0x80, 0xFE])  # BRA * (forever)
    rom[: len(code)] = code
    rom[0x10] = 0x40  # RTI, for the interrupts
    header = 0x7FC0
    rom[header : header + 21] = b"NBT TEST CARTRIDGE   "
    rom[header + 0x15] = 0x20  # LoROM
    rom[header + 0x16] = 0x02  # ROM, RAM and battery
    rom[header + 0x17] = 0x05  # 32 KiB of ROM
    rom[header + 0x18] = 0x01  # 2 KiB of RAM
    rom[header + 0x19] = 0x01  # North America
    for vector in (0x7FEA, 0x7FEE, 0x7FFA, 0x7FFE):  # NMI and IRQ, native and emulation
        rom[vector : vector + 2] = struct.pack("<H", 0x8010)
    rom[0x7FFC:0x7FFE] = struct.pack("<H", 0x8000)  # reset
    rom[header + 0x1C : header + 0x20] = b"\xff\xff\x00\x00"
    checksum = sum(rom) & 0xFFFF
    rom[header + 0x1C : header + 0x20] = struct.pack("<HH", checksum ^ 0xFFFF, checksum)
    return bytes(rom)


if __name__ == "__main__":
    if len(sys.argv) != 2:
        sys.exit(__doc__)
    with open(sys.argv[1], "wb") as out:
        out.write(cartridge())
