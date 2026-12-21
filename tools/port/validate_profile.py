#!/usr/bin/env python3
"""Fail-closed patch-site validator for the target GTA VI executable."""
import argparse
import hashlib
import json
import struct
import sys
from pathlib import Path


def num(value):
    return int(value, 0) if isinstance(value, str) else int(value)


def elf_info(data):
    if len(data) < 64 or data[:4] != b"\x7fELF" or data[4:7] != bytes((2, 1, 1)):
        raise ValueError("not ELF64 little-endian")
    elf_type, machine = struct.unpack_from("<HH", data, 16)
    if machine != 62:
        raise ValueError("ELF machine is not x86-64")
    phoff = struct.unpack_from("<Q", data, 32)[0]
    entsize, count = struct.unpack_from("<HH", data, 54)
    if entsize < 56 or count == 0 or phoff + entsize * count > len(data):
        raise ValueError("invalid program-header table")
    loads = []
    for index in range(count):
        offset = phoff + index * entsize
        kind, flags = struct.unpack_from("<II", data, offset)
        file_offset, vaddr, _paddr, file_size, mem_size, _align = struct.unpack_from(
            "<QQQQQQ", data, offset + 8
        )
        if kind != 1:
            continue
        if file_offset + file_size > len(data) or file_size > mem_size:
            raise ValueError(f"invalid PT_LOAD segment {index}")
        loads.append((vaddr, file_offset, file_size, flags))
    if not loads:
        raise ValueError("no file-backed PT_LOAD segments")
    return elf_type, machine, loads


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--profile", required=True, type=Path)
    parser.add_argument("--param", required=True, type=Path)
    parser.add_argument("--elf", required=True, type=Path)
    args = parser.parse_args()

    try:
        profile = json.loads(args.profile.read_text(encoding="utf-8"))
        metadata = json.loads(args.param.read_text(encoding="utf-8"))
        elf = args.elf.read_bytes()

        if profile.get("status") != "verified":
            raise ValueError("profile status is not 'verified'")
        if profile.get("title_id") != metadata.get("titleId"):
            raise ValueError("profile/param Title ID mismatch")
        if profile.get("version") != metadata.get("contentVersion"):
            raise ValueError("profile/param content version mismatch")
        if profile.get("title_id") != "PPSA01547" or profile.get("version") != "01.003.001":
            raise ValueError("wrong target profile")
        if profile.get("address_convention") != "main_program_relative_elf_vaddr":
            raise ValueError("address_convention must be main_program_relative_elf_vaddr")

        expected_type = num(profile.get("elf_type", "0xfe10"))
        elf_type, machine, load_segments = elf_info(elf)
        if elf_type != expected_type:
            raise ValueError(f"ELF type mismatch: got {elf_type:#x}, expected {expected_type:#x}")
        if machine != 62:
            raise ValueError("ELF machine mismatch")

        expected_elf_sha = profile.get("executable", {}).get("embedded_elf_sha256")
        if expected_elf_sha and hashlib.sha256(elf).hexdigest().lower() != expected_elf_sha.lower():
            raise ValueError("embedded ELF SHA-256 does not match the target profile")

        if not profile.get("patch_sites"):
            raise ValueError("patch_sites is empty")
        required = set(profile.get("required_groups", []))
        validated = set(profile.get("validated_groups", []))
        if not required.issubset(validated):
            missing = ", ".join(sorted(required - validated))
            raise ValueError(f"required patch groups are not validated: {missing}")

        seen = set()
        for index, site in enumerate(profile["patch_sites"]):
            name = site.get("name", f"site-{index}")
            address = num(site["address"])
            expected = bytes.fromhex(site["expected"])
            replacement = bytes.fromhex(site["replacement"])
            if not expected or len(expected) != len(replacement):
                raise ValueError(f"{name}: expected/replacement lengths differ or are empty")
            if address in seen:
                raise ValueError(f"{name}: duplicate main-program-relative address")
            seen.add(address)

            file_offset = None
            for virtual_address, segment_offset, file_size, _flags in load_segments:
                if virtual_address <= address and address + len(expected) <= virtual_address + file_size:
                    file_offset = segment_offset + (address - virtual_address)
                    break
            if file_offset is None:
                raise ValueError(
                    f"{name}: address {address:#x} is not within a file-backed PT_LOAD segment"
                )
            actual = elf[file_offset:file_offset + len(expected)]
            if actual != expected:
                raise ValueError(f"{name}: expected-byte signature mismatch at {address:#x}")

        print(f"PROFILE VERIFIED: {len(seen)} target patch sites")
        return 0
    except (OSError, json.JSONDecodeError, ValueError, KeyError, TypeError, struct.error) as error:
        print(f"PROFILE BLOCKED: {error}", file=sys.stderr)
        return 2


if __name__ == "__main__":
    raise SystemExit(main())
