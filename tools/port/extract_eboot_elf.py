#!/usr/bin/env python3
"""Extract the single embedded PS5 SCE ELF from a local eboot.bin; never modifies input."""
import argparse, hashlib, json, struct, sys
from pathlib import Path

MAGIC=b"\x7fELF"
EM_X86_64=62
ET_SCE_EXEC=0xFE10

def fail(msg):
    raise ValueError(msg)

def candidate(buf, off):
    if off+64>len(buf) or buf[off:off+4]!=MAGIC: return None
    ident=buf[off:off+16]
    if ident[4:7]!=bytes((2,1,1)): return None
    et, machine, ver=struct.unpack_from("<HHI",buf,off+16)
    entry, phoff, shoff=struct.unpack_from("<QQQ",buf,off+24)
    flags, ehsize, phentsize, phnum=struct.unpack_from("<IHHH",buf,off+48)
    if et not in (2,3,ET_SCE_EXEC) or machine!=EM_X86_64 or ver!=1 or ehsize!=64: return None
    if phentsize<56 or phnum<1 or phnum>4096 or phoff+phentsize*phnum>len(buf)-off: return None
    loads=0
    for i in range(phnum):
        p=off+phoff+i*phentsize
        typ=struct.unpack_from("<I",buf,p)[0]
        po,pv,pp,fs,ms,al=struct.unpack_from("<QQQQQQ",buf,p+8)
        if typ==1:
            if fs>ms or po+fs>len(buf)-off: return None
            loads+=1
    if not loads: return None
    return {"offset":off,"type":et,"machine":machine,"entry":entry,"program_headers":phnum,"load_segments":loads}

def main():
    ap=argparse.ArgumentParser()
    ap.add_argument("--eboot",required=True,type=Path)
    ap.add_argument("--param",required=True,type=Path)
    ap.add_argument("--out",required=True,type=Path)
    ap.add_argument("--report",type=Path)
    a=ap.parse_args()
    try:
        wrapper=a.eboot.read_bytes()
        params=json.loads(a.param.read_text(encoding="utf-8"))
        if params.get("titleId")!="PPSA01547" or params.get("contentVersion")!="01.003.001":
            fail("param.json is not PPSA01547 / 01.003.001")
        hits=[]; pos=0
        while True:
            pos=wrapper.find(MAGIC,pos)
            if pos<0: break
            c=candidate(wrapper,pos)
            if c: hits.append(c)
            pos+=4
        if len(hits)!=1: fail(f"expected one valid SCE ELF64 x86-64 image; found {len(hits)}")
        c=hits[0]; elf=wrapper[c["offset"]:]
        if not candidate(elf,0): fail("extracted ELF did not pass validation")
        a.out.parent.mkdir(parents=True,exist_ok=True); a.out.write_bytes(elf)
        report={"title_id":params["titleId"],"content_version":params["contentVersion"],
          "content_id":params.get("contentId"),"wrapper_size":len(wrapper),
          "wrapper_sha256":hashlib.sha256(wrapper).hexdigest(),"embedded_elf_offset":hex(c["offset"]),
          "embedded_elf_size":len(elf),"embedded_elf_sha256":hashlib.sha256(elf).hexdigest(),
          "elf_type":hex(c["type"]),"elf_machine":c["machine"],"elf_entry":hex(c["entry"]),
          "program_headers":c["program_headers"],"load_segments":c["load_segments"]}
        if a.report:
            a.report.parent.mkdir(parents=True,exist_ok=True)
            a.report.write_text(json.dumps(report,indent=2)+"\n",encoding="utf-8")
        print(json.dumps(report,indent=2))
    except (OSError,json.JSONDecodeError,ValueError,KeyError,struct.error) as e:
        print(f"ERROR: {e}",file=sys.stderr); return 2
    return 0

if __name__=="__main__": raise SystemExit(main())
