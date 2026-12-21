#!/usr/bin/env python3
"""CI checks for the target port scaffold; release mode is deliberately fail-closed."""
import argparse,json,sys
from pathlib import Path
ROOT=Path(__file__).resolve().parents[2]

def main():
    ap=argparse.ArgumentParser(); ap.add_argument("--release",action="store_true"); a=ap.parse_args()
    p=json.loads((ROOT/"profiles/gta6/PPSA01547-01.003.001.json").read_text())
    assert p["title_id"]=="PPSA01547" and p["version"]=="01.003.001"
    assert p["status"] in ("research_required","verified")
    for f in ("README.md","PORTING_STATUS.md",".gitmodules","tools/port/extract_eboot_elf.py","tools/port/validate_profile.py"):
        if not (ROOT/f).is_file(): raise SystemExit(f"missing required file: {f}")
    if not (ROOT/"upstream/Makefile").is_file(): raise SystemExit("upstream submodule not initialized; clone with --recurse-submodules")
    for f in ("eboot.bin","param.json","eboot-embedded.elf"):
        if (ROOT/f).exists(): raise SystemExit(f"{f} must not be committed")
    print("Repository metadata, upstream pin and repository hygiene: OK")
    if a.release:
        if p.get("status")!="verified": raise SystemExit("release blocked: target profile not verified")
        if not p.get("patch_sites"): raise SystemExit("release blocked: no validated patch sites")
        required=("game.c","gametab.c","patches.c","patches_gen.c","patches_vipatch.c")
        overlay=ROOT/"port/overlay/games/gta6"
        for f in required:
            if not (overlay/f).is_file(): raise SystemExit(f"release blocked: missing port/overlay/games/gta6/{f}")
        print("Release overlay and profile gate: ready")
    elif p.get("status")!="verified":
        print("Release gate: BLOCKED until all 01.003.001 target sites and overlays are verified")
    return 0
if __name__=="__main__": raise SystemExit(main())
