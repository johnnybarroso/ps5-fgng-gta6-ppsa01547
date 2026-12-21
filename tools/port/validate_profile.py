#!/usr/bin/env python3
"""Fail-closed patch-site validator for the target GTA VI executable."""
import argparse,json,struct,sys
from pathlib import Path

def num(v): return int(v,0) if isinstance(v,str) else int(v)

def segments(data):
    if data[:4]!=b"\x7fELF" or data[4:7]!=bytes((2,1,1)): raise ValueError("not ELF64 little-endian")
    if struct.unpack_from("<H",data,18)[0]!=62: raise ValueError("ELF machine is not x86-64")
    phoff=struct.unpack_from("<Q",data,32)[0]
    entsize,count=struct.unpack_from("<HH",data,54)
    if entsize<56 or count==0 or phoff+entsize*count>len(data): raise ValueError("invalid program-header table")
    out=[]
    for i in range(count):
        o=phoff+i*entsize; typ=struct.unpack_from("<I",data,o)[0]
        po,pv,pp,fs,ms,al=struct.unpack_from("<QQQQQQ",data,o+8)
        if typ==1:
            if po+fs>len(data) or fs>ms: raise ValueError(f"invalid PT_LOAD segment {i}")
            out.append((pv,po,fs))
    if not out: raise ValueError("no file-backed PT_LOAD segments")
    return out

def main():
    ap=argparse.ArgumentParser()
    ap.add_argument("--profile",required=True,type=Path)
    ap.add_argument("--param",required=True,type=Path)
    ap.add_argument("--elf",required=True,type=Path)
    a=ap.parse_args()
    try:
        p=json.loads(a.profile.read_text()); meta=json.loads(a.param.read_text()); data=a.elf.read_bytes()
        if p.get("status")!="verified": raise ValueError("profile is not marked verified")
        if p.get("title_id")!=meta.get("titleId") or p.get("version")!=meta.get("contentVersion"): raise ValueError("profile/param mismatch")
        if p.get("title_id")!="PPSA01547" or p.get("version")!="01.003.001": raise ValueError("wrong target profile")
        if not p.get("patch_sites"): raise ValueError("patch_sites is empty")
        if p.get("address_base") is None: raise ValueError("address_base is unset")
        required=set(p.get("required_groups",[])); validated=set(p.get("validated_groups",[]))
        if not required.issubset(validated): raise ValueError("not all required patch groups are validated")
        seg=segments(data); base=num(p["address_base"]); seen=set()
        for i,s in enumerate(p["patch_sites"]):
            name=s.get("name",f"site-{i}"); addr=num(s["address"])+base
            expected=bytes.fromhex(s["expected"]); replacement=bytes.fromhex(s["replacement"])
            if not expected or len(expected)!=len(replacement): raise ValueError(f"{name}: expected/replacement lengths differ or are empty")
            if addr in seen: raise ValueError(f"{name}: duplicate address")
            seen.add(addr); off=None
            for va,fo,fs in seg:
                if va<=addr and addr+len(expected)<=va+fs: off=fo+(addr-va); break
            if off is None: raise ValueError(f"{name}: address {addr:#x} is not in a file-backed PT_LOAD")
            actual=data[off:off+len(expected)]
            if actual!=expected: raise ValueError(f"{name}: signature mismatch at {addr:#x}")
        print(f"PROFILE VERIFIED: {len(seen)} patch sites")
    except (OSError,json.JSONDecodeError,ValueError,KeyError,TypeError,struct.error) as e:
        print(f"PROFILE BLOCKED: {e}",file=sys.stderr); return 2
    return 0

if __name__=="__main__": raise SystemExit(main())
