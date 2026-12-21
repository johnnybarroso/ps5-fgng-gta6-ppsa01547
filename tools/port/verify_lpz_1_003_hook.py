#!/usr/bin/env python3
"""Read-only verifier for a public GTA VI 01.003.001 flip-call signature.

Accepts a PS5 SCE ELF or an eboot wrapper containing its ELF at offset 0x1a0.
It reports virtual addresses using PT_LOAD mappings. It never patches the input.
"""
from __future__ import annotations
import argparse
import hashlib
import json
import struct
from pathlib import Path

MAGIC = b"\x7fELF"
WRAPPER_ELF_OFFSET = 0x1A0
SIGNATURE = bytes.fromhex("e8 10 23 a3 00")


def unwrap(data: bytes) -> tuple[bytes, int]:
    if data.startswith(MAGIC):
        return data, 0
    if data[WRAPPER_ELF_OFFSET:WRAPPER_ELF_OFFSET + 4] == MAGIC:
        return data[WRAPPER_ELF_OFFSET:], WRAPPER_ELF_OFFSET
    pos = data.find(MAGIC)
    if pos >= 0:
        return data[pos:], pos
    raise ValueError("ELF header not found")


def segments(elf: bytes):
    if len(elf) < 0x40 or elf[:4] != MAGIC or elf[4] != 2 or elf[5] != 1:
        raise ValueError("expected ELF64 little-endian")
    phoff = struct.unpack_from("<Q", elf, 32)[0]
    entsize, count = struct.unpack_from("<HH", elf, 54)
    if entsize < 56 or phoff + entsize * count > len(elf):
        raise ValueError("invalid program-header table")
    out = []
    for i in range(count):
        off = phoff + i * entsize
        typ, flags = struct.unpack_from("<II", elf, off)
        fileoff, va, _pa, filesz, memsz, _align = struct.unpack_from("<QQQQQQ", elf, off + 8)
        if typ == 1:
            if fileoff + filesz > len(elf):
                raise ValueError(f"PT_LOAD {i} extends beyond ELF")
            out.append(dict(index=i, offset=fileoff, vaddr=va, filesz=filesz,
                            memsz=memsz, flags=flags))
    if not out:
        raise ValueError("no PT_LOAD segments")
    return out


def va_to_file(segs, va: int, size: int = 1):
    for seg in segs:
        if seg["vaddr"] <= va and va + size <= seg["vaddr"] + seg["filesz"]:
            return seg["offset"] + va - seg["vaddr"]
    return None


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--eboot", required=True, type=Path)
    ap.add_argument("--out", type=Path)
    args = ap.parse_args()
    wrapper = args.eboot.read_bytes()
    elf, wrapper_offset = unwrap(wrapper)
    segs = segments(elf)
    matches = []
    cursor = 0
    while True:
        fileoff = elf.find(SIGNATURE, cursor)
        if fileoff < 0:
            break
        for seg in segs:
            if seg["offset"] <= fileoff < seg["offset"] + seg["filesz"]:
                va = seg["vaddr"] + fileoff - seg["offset"]
                target = va + len(SIGNATURE) + struct.unpack_from("<i", SIGNATURE, 1)[0]
                stub_off = va_to_file(segs, target, 6)
                stub = elf[stub_off:stub_off + 6] if stub_off is not None else b""
                slot = None
                slot_off = None
                slot_bytes = None
                if len(stub) == 6 and stub[:2] == b"\xff\x25":
                    slot = target + 6 + struct.unpack_from("<i", stub, 2)[0]
                    slot_off = va_to_file(segs, slot, 8)
                    slot_bytes = elf[slot_off:slot_off + 8].hex() if slot_off is not None else None
                matches.append({
                    "main_program_relative_vaddr": hex(va),
                    "elf_file_offset": hex(fileoff),
                    "wrapper_file_offset": hex(fileoff + wrapper_offset),
                    "call_target": hex(target),
                    "stub_bytes": stub.hex(),
                    "stub_is_ff25": len(stub) == 6 and stub[:2] == b"\xff\x25",
                    "indirect_slot_vaddr": hex(slot) if slot is not None else None,
                    "slot_file_offset": hex(slot_off) if slot_off is not None else None,
                    "slot_file_bytes": slot_bytes,
                })
                break
        cursor = fileoff + 1
    report = {
        "wrapper_sha256": hashlib.sha256(wrapper).hexdigest(),
        "embedded_elf_sha256": hashlib.sha256(elf).hexdigest(),
        "embedded_elf_offset": hex(wrapper_offset),
        "embedded_elf_size": len(elf),
        "signature": SIGNATURE.hex(),
        "match_count": len(matches),
        "matches": matches,
        "image_end_vaddr": hex(max(s["vaddr"] + s["memsz"] for s in segs)),
        "warning": "Static candidate only; this does not prove the import NID, runtime base, or the other FGNG hooks.",
    }
    output = json.dumps(report, indent=2) + "\n"
    if args.out:
        args.out.write_text(output, encoding="utf-8")
    print(output, end="")


if __name__ == "__main__":
    main()
