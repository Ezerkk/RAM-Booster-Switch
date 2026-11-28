#!/usr/bin/env python3
"""
RAM Booster - Mesosphere Patcher Tool
Author: Ezerkk

Extracts the official `mesosphere.bin` from an Atmosphere `package3` binary
and generates patched kernel variants (Safe +1.85MB, 40MB, 50MB, 60MB, 64MB)
for use with Hekate (`kernel=atmosphere/mesosphere_*.bin`) and Ultrahand Overlay.

Usage:
    python patch_mesosphere.py <path/to/package3> <ams_major_minor> <output_dir>

Example:
    python patch_mesosphere.py package3 1.12 "RAM Booster/data"
"""

import os
import struct
import sys
from pathlib import Path


def extract_mesosphere_from_package3(pkg3_bytes: bytes) -> bytes:
    if pkg3_bytes[:4] != b"PK31":
        raise ValueError("Invalid package3 header (expected PK31).")
    meta_offset = struct.unpack_from("<I", pkg3_bytes, 4)[0]
    if pkg3_bytes[meta_offset : meta_offset + 4] != b"FSS0":
        raise ValueError("Invalid FSS0 metadata header inside package3.")

    content_header_offset = meta_offset + struct.unpack_from("<I", pkg3_bytes, meta_offset + 0x0C)[0]
    content_count = struct.unpack_from("<I", pkg3_bytes, meta_offset + 0x10)[0]

    for i in range(content_count):
        entry_off = content_header_offset + i * 0x20
        offset, size, content_type = struct.unpack_from("<III", pkg3_bytes, entry_off)
        name = pkg3_bytes[entry_off + 0x10 : entry_off + 0x20].split(b"\x00", 1)[0].decode("ascii", errors="replace")
        if name == "mesosphere" or content_type == 0x0A:
            meso = pkg3_bytes[offset : offset + size]
            if meso[4:8] != b"MSS1":
                raise ValueError(f"Extracted mesosphere lacks MSS1 magic (got {meso[4:8]!r}).")
            return meso

    raise RuntimeError("Could not find mesosphere entry inside package3.")


def find_u32_pattern(buf: bytes, pattern: list[int], start: int = 0, end: int | None = None) -> list[int]:
    if end is None:
        end = len(buf)
    raw = b"".join(struct.pack("<I", w) for w in pattern)
    hits = []
    pos = start
    while True:
        idx = buf.find(raw, pos, end)
        if idx == -1:
            break
        if idx % 4 == 0:
            hits.append(idx)
        pos = idx + 4
    return hits


def encode_movk_x0_lsl16(imm16: int) -> int:
    # movk x0, #imm16, lsl #16
    return 0xF2A00000 | ((imm16 & 0xFFFF) << 5) | 0


def patch_u32(buf: bytearray, offset: int, expected: int, replacement: int) -> None:
    actual = struct.unpack_from("<I", buf, offset)[0]
    if actual != expected:
        raise RuntimeError(
            f"Patch mismatch at 0x{offset:X}: expected 0x{expected:08X}, found 0x{actual:08X}"
        )
    struct.pack_into("<I", buf, offset, replacement)


def patch_mesosphere_112_style(stock: bytes, version_label: str, out_dir: Path) -> None:
    """
    Locates and patches KSystemControl::Init::GetAppletPoolSize() and
    KSystemControl::Init::GetMinimumNonSecureSystemPoolSize() in Atmosphere 1.12+ mesosphere.
    """
    # 1) Locate GetMinimumNonSecureSystemPoolSize:
    #    mov x1, #0x4000          (d2880001)
    #    movk x1, #0x2a0, lsl #16 (f2a05401)
    #    cmp w0, w2               (6b02001f)
    #    ldp x29, x30, [sp], #16  (a8c17bfd)
    #    add x0, x1, #0x200, lsl #12 (91480020)
    min_sys_hits = find_u32_pattern(stock, [0xD2880001, 0xF2A05401, 0x6B02001F, 0xA8C17BFD, 0x91480020])
    if len(min_sys_hits) != 1:
        raise RuntimeError(f"Expected 1 GetMinimumNonSecureSystemPoolSize match, found {len(min_sys_hits)}")
    min_sys_add_off = min_sys_hits[0] + 16  # points to 0x91480020

    # 2) Locate the 40MB return block inside GetAppletPoolSize:
    #    mov x0, #0xffffffffffff0000  (929fffe0)
    #    movk x0, #0xfd80, lsl #16    (f2bfb000) -> -40MB
    #    add x0, x19, x0              (8b000260)
    ret40_hits = find_u32_pattern(stock, [0x929FFFE0, 0xF2BFB000, 0x8B000260])
    if len(ret40_hits) != 1:
        raise RuntimeError(f"Expected 1 GetAppletPoolSize -40MB block match, found {len(ret40_hits)}")
    ret40_off = ret40_hits[0]
    movk_off = ret40_off + 4

    # Check the two branch guards immediately above ret40_off:
    #   ret40_off - 0x04: b.ls 0x... (54fffe89)  -> replace with NOP (d503201f)
    #   ret40_off - 0x38: b.hi ret40_off (540001c8) -> replace with B ret40_off (1400000e)
    bls_off = ret40_off - 0x04
    bhi_off = ret40_off - 0x38

    out_dir.mkdir(parents=True, exist_ok=True)

    # Safe variant: only applies Craftyawesome +1.85MB (keeps stock 40MB + working browser on HOS 23.x)
    safe_buf = bytearray(stock)
    patch_u32(safe_buf, min_sys_add_off, 0x91480020, 0x9140F820)
    (out_dir / f"mesosphere_safe_{version_label}.bin").write_bytes(safe_buf)
    print(f"[OK] mesosphere_safe_{version_label}.bin (stock applet + 1.85MB)")

    # Boosted variants: 40MB, 50MB, 60MB, 64MB (+1.85MB each)
    for mb in (40, 50, 60, 64):
        imm16 = (0x10000 - (mb * 16)) & 0xFFFF  # each MB = 0x10 << 16
        movk_insn = encode_movk_x0_lsl16(imm16)

        buf = bytearray(stock)
        patch_u32(buf, bhi_off, 0x540001C8, 0x1400000E)  # b ret40_off
        patch_u32(buf, bls_off, 0x54FFFE89, 0xD503201F)  # nop
        patch_u32(buf, movk_off, 0xF2BFB000, movk_insn)  # movk x0, #-N_MB, lsl #16
        patch_u32(buf, min_sys_add_off, 0x91480020, 0x9140F820)  # +1.85MB
        (out_dir / f"mesosphere_{mb}MB_{version_label}.bin").write_bytes(buf)
        print(f"[OK] mesosphere_{mb}MB_{version_label}.bin ({mb}MB + 1.85MB = {mb + 1.85:.2f}MB)")


def main() -> int:
    if len(sys.argv) != 4:
        print(__doc__.strip())
        return 1

    pkg3_path = Path(sys.argv[1])
    ams_ver = sys.argv[2]
    out_dir = Path(sys.argv[3])

    data = pkg3_path.read_bytes()
    if data[:4] == b"PK31":
        meso = extract_mesosphere_from_package3(data)
        print(f"Extracted mesosphere.bin from package3 ({len(meso)} bytes)")
    elif data[4:8] == b"MSS1":
        meso = data
        print(f"Loaded raw mesosphere.bin ({len(meso)} bytes)")
    else:
        raise ValueError("Input must be an Atmosphere package3 (PK31) or mesosphere.bin (MSS1).")

    patch_mesosphere_112_style(meso, ams_ver, out_dir)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
