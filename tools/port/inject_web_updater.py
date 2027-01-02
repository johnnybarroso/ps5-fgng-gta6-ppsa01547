#!/usr/bin/env python3
"""Inject the browser-side FGNG community updater into upstream web/index.html.

The updater only downloads and verifies a compatible ELF. Upload/reload remains an
explicit user action in Payload Manager; this script does not invent a console API.
"""
from pathlib import Path
import os
import re
import sys

HTML = Path("web/index.html")
CURRENT_VERSION = os.environ.get("FGNG_COMMUNITY_VERSION", "v1.0.0-lsfg4").strip()
if not re.fullmatch(r"v?\d+\.\d+\.\d+(?:-[0-9A-Za-z.-]+)?", CURRENT_VERSION):
    raise SystemExit(f"invalid FGNG_COMMUNITY_VERSION: {CURRENT_VERSION!r}")
if not HTML.is_file():
    raise SystemExit("web/index.html not found; run from the upstream FGNG source root")

src = HTML.read_text(encoding="utf-8")
if "id=\"fgng-updater\"" in src:
    raise SystemExit("updater already injected; refusing to duplicate it")
if src.count("</style>") != 1 or src.count("</body>") != 1:
    raise SystemExit("unexpected upstream web/index.html structure")

css = r"""
/* FGNG community credits and updater */
#fgng-credits .credits-list { margin:0; padding:.85rem 1.2rem 1rem 2.2rem; }
#fgng-credits .credits-list li { padding:.22rem 0; }
#fgng-credits .credits-list a { color:var(--gold); text-decoration:none; }
#fgng-credits .credits-list a:hover { text-decoration:underline; }
/* FGNG community updater */
#fgng-updater .update-meta { display:grid; grid-template-columns:1fr 1fr; gap:.5rem; padding:.9rem 1rem; }
#fgng-updater .update-meta div { min-width:0; }
#fgng-updater .update-meta small { display:block; color:var(--dim); font-size:.72rem; }
#fgng-updater .update-meta b { overflow-wrap:anywhere; }
#fgng-updater .update-actions { display:flex; flex-wrap:wrap; gap:.6rem; padding:.2rem 1rem 1rem; }
#fgng-updater .update-status { padding:0 1rem .9rem; margin:0; color:var(--dim); font-size:.86rem; overflow-wrap:anywhere; }
#fgng-updater .update-status.bad { color:var(--coral); }
#fgng-updater .update-status.good { color:var(--gold); }
#fgng-updater .update-note { padding:0 1rem .9rem; margin:0; color:var(--dim); font-size:.8rem; }
#fgng-updater button:disabled { opacity:.55; cursor:wait; }
"""
credits = r"""
  <section id="fgng-credits">
    <h2>Credits</h2>
    <div class="card">
      <ul class="credits-list">
        <li><a href="https://github.com/johnnybarroso" target="_blank" rel="noopener noreferrer">Johnny Barroso</a> — community integration</li>
        <li><a href="https://github.com/Swordpdf" target="_blank" rel="noopener noreferrer">Swordpdf</a> — original FGNG project and LSFG4 backend</li>
        <li><a href="https://github.com/bsk193" target="_blank" rel="noopener noreferrer">bsk193</a> — original FGNG project and LSFG4 backend</li>
        <li><a href="https://github.com/jamesst20" target="_blank" rel="noopener noreferrer">jamesst20</a> — GTA VI multi-version profile architecture</li>
      </ul>
    </div>
  </section>
"""
panel = r"""
  <section id="fgng-updater">
    <h2>FGNG Updater</h2>
    <div class="card">
      <div class="update-meta">
        <div><small>Installed community build</small><b id="fgng-installed">__FGNG_CURRENT_VERSION__</b></div>
        <div><small>Compatible game profile</small><b>PPSA01547 · 01.003.001</b></div>
      </div>
      <p class="update-status" id="fgng-update-status" role="status" aria-live="polite">Checking for updates…</p>
      <div class="update-actions">
        <button class="act" id="fgng-check" type="button">Check for updates</button>
        <button class="act" id="fgng-download" type="button" hidden>Download update</button>
      </div>
      <p class="update-note">Automatic checks run when this page opens, when you return to it, hourly while it stays open, and when GTA VI starts while this page is open and active. If a compatible update is found at game start, this page asks whether to download it. The updater verifies the ELF SHA-256 checksum but does not install or reload payloads. After downloading, back up the current ELF, install the new file through Payload Manager, reload FGNG, and restart GTA VI. Only use this build with the game profile shown above.</p>
    </div>
  </section>
"""
js = r"""
<script>
"use strict";
(() => {
  const CURRENT = "__FGNG_CURRENT_VERSION__";
  const PAYLOAD_ID = "fgng-gta6-multiversion-lsfg4";
  const RELEASES = "https://api.github.com/repos/johnnybarroso/ps5-fgng-gta6-ppsa01547/releases?per_page=100";
  const ASSET_NAME = "FGNG-GTA6-PPSA01547-01.003.001-LSFG4.elf";
  const RAW_BASE = "https://raw.githubusercontent.com/johnnybarroso/ps5-fgng-gta6-ppsa01547/updates/";
  const MANIFEST_URL = RAW_BASE + "manifest.json";
  const $u = (id) => document.getElementById(id);
  const status = $u("fgng-update-status"), check = $u("fgng-check"), download = $u("fgng-download");
  let candidate = null, checking = false, lastCheck = 0, promptAfterCheck = false;

  function say(message, kind) {
    status.textContent = message;
    status.className = "update-status" + (kind ? " " + kind : "");
  }
  function versionParts(v) {
    const m = /^v?(0|[1-9]\d*)\.(0|[1-9]\d*)\.(0|[1-9]\d*)(?:-([0-9A-Za-z.-]+))?(?:\+[0-9A-Za-z.-]+)?$/.exec(String(v || ""));
    if (!m) return null;
    return { core:m.slice(1,4).map(Number), pre:m[4] ? m[4].split(".") : null };
  }
  function compareVersion(left, right) {
    const a=versionParts(left), b=versionParts(right);
    if (!a || !b) throw new Error("Unsupported release version format");
    for (let i=0;i<3;i++) if (a.core[i]!==b.core[i]) return a.core[i]>b.core[i] ? 1 : -1;
    if (!a.pre && !b.pre) return 0;
    if (!a.pre) return 1;
    if (!b.pre) return -1;
    for (let i=0;i<Math.max(a.pre.length,b.pre.length);i++) {
      if (a.pre[i]===undefined) return -1;
      if (b.pre[i]===undefined) return 1;
      const an=/^\d+$/.test(a.pre[i]), bn=/^\d+$/.test(b.pre[i]);
      if (an && bn) {
        const x=Number(a.pre[i]), y=Number(b.pre[i]);
        if (x!==y) return x>y ? 1 : -1;
      } else if (an!==bn) return an ? -1 : 1;
      else if (a.pre[i]!==b.pre[i]) return a.pre[i]>b.pre[i] ? 1 : -1;
    }
    return 0;
  }
  function validateManifest(m, release, rawBase, assetName) {
    if (!m || m.version !== release.version || m.title_id !== "PPSA01547" ||
        m.game_version !== "01.003.001" || m.filename !== assetName)
      throw new Error("Update manifest does not match the supported GTA VI profile");
    const digest=String(m.sha256 || "").toLowerCase();
    if (!/^[a-f0-9]{64}$/.test(digest) || digest !== release.checksum)
      throw new Error("Update manifest SHA-256 does not match GitHub release metadata");
    const expectedUrl=rawBase + assetName;
    if (m.download_url !== expectedUrl)
      throw new Error("Update manifest download URL is not the approved CORS-enabled asset");
    return expectedUrl;
  }
  function shouldPromptForGameStart(previousState, nextState, observedWaiting) {
    const active = nextState === "starting" || nextState === "running" || nextState === "paused" || nextState === "unlocked";
    return Boolean(observedWaiting) && previousState === "waiting-for-game" && active;
  }
  function hex(bytes) { return Array.from(bytes, b => b.toString(16).padStart(2, "0")).join(""); }
  function sha256(input) {
    const K = [
      0x428a2f98,0x71374491,0xb5c0fbcf,0xe9b5dba5,0x3956c25b,0x59f111f1,0x923f82a4,0xab1c5ed5,
      0xd807aa98,0x12835b01,0x243185be,0x550c7dc3,0x72be5d74,0x80deb1fe,0x9bdc06a7,0xc19bf174,0xe49b69c1,
      0xefbe4786,0x0fc19dc6,0x240ca1cc,0x2de92c6f,0x4a7484aa,0x5cb0a9dc,0x76f988da,0x983e5152,
      0xa831c66d,0xb00327c8,0xbf597fc7,0xc6e00bf3,0xd5a79147,0x06ca6351,0x14292967,0x27b70a85,
      0x2e1b2138,0x4d2c6dfc,0x53380d13,0x650a7354,0x766a0abb,0x81c2c92e,0x92722c85,0xa2bfe8a1,
      0xa81a664b,0xc24b8b70,0xc76c51a3,0xd192e819,0xd6990624,0xf40e3585,0x106aa070,0x19a4c116,
      0x1e376c08,0x2748774c,0x34b0bcb5,0x391c0cb3,0x4ed8aa4a,0x5b9cca4f,0x682e6ff3,0x748f82ee,
      0x78a5636f,0x84c87814,0x8cc70208,0x90befffa,0xa4506ceb,0xbef9a3f7,0xc67178f2
    ];
    const rotr = (x,n) => (x >>> n) | (x << (32-n));
    const len = input.length, bitLen = len * 8, padded = new Uint8Array(((len + 9 + 63) >> 6) << 6);
    padded.set(input); padded[len] = 0x80;
    const dv = new DataView(padded.buffer);
    dv.setUint32(padded.length - 8, Math.floor(bitLen / 0x100000000), false);
    dv.setUint32(padded.length - 4, bitLen >>> 0, false);
    let h = [0x6a09e667,0xbb67ae85,0x3c6ef372,0xa54ff53a,0x510e527f,0x9b05688c,0x1f83d9ab,0x5be0cd19];
    const w = new Uint32Array(64);
    for (let off=0; off<padded.length; off+=64) {
      for (let i=0;i<16;i++) w[i]=dv.getUint32(off+i*4,false);
      for (let i=16;i<64;i++) {
        const x=w[i-15], y=w[i-2], s0=rotr(x,7)^rotr(x,18)^(x>>>3), s1=rotr(y,17)^rotr(y,19)^(y>>>10);
        w[i]=(w[i-16]+s0+w[i-7]+s1)>>>0;
      }
      let [a,b,c,d,e,f,g,hh]=h;
      for (let i=0;i<64;i++) {
        const S1=rotr(e,6)^rotr(e,11)^rotr(e,25), ch=(e&f)^(~e&g);
        const t1=(hh+S1+ch+K[i]+w[i])>>>0, S0=rotr(a,2)^rotr(a,13)^rotr(a,22), maj=(a&b)^(a&c)^(b&c);
        const t2=(S0+maj)>>>0;
        hh=g; g=f; f=e; e=(d+t1)>>>0; d=c; c=b; b=a; a=(t1+t2)>>>0;
      }
      h=h.map((v,i)=>(v+[a,b,c,d,e,f,g,hh][i])>>>0);
    }
    const out=new Uint8Array(32), od=new DataView(out.buffer);
    h.forEach((v,i)=>od.setUint32(i*4,v,false));
    return hex(out);
  }
  async function checkUpdates(force, promptIfAvailable) {
    if (checking) { if (promptIfAvailable) promptAfterCheck = true; return; }
    const now=Date.now();
    if (!force && now-lastCheck < 5*60*1000) return;
    checking=true; check.disabled=true; download.hidden=true; candidate=null;
    say("Checking GitHub releases for a compatible FGNG build…");
    try {
      const r=await fetch(RELEASES,{cache:"no-store",mode:"cors",credentials:"omit",headers:{Accept:"application/vnd.github+json"}});
      if (!r.ok) throw new Error("GitHub releases request failed (HTTP "+r.status+")");
      const releases=await r.json();
      if (!Array.isArray(releases)) throw new Error("Invalid GitHub releases response");
      let match=null;
      for (const release of releases) {
        if (!release || release.draft || !release.tag_name || !versionParts(release.tag_name) || !Array.isArray(release.assets)) continue;
        const asset=release.assets.find(x=>x && x.name===ASSET_NAME);
        if (!asset) continue;
        const candidate={version:release.tag_name,filename:asset.name,digest:String(asset.digest || ""),html_url:release.html_url};
        if (!match || compareVersion(candidate.version,match.version)>0) match=candidate;
      }
      if (!match) throw new Error("No release contains the compatible PPSA01547 01.003.001 ELF asset");
      const checksum=match.digest.replace(/^sha256:/i,"").toLowerCase();
      if (!/^[a-f0-9]{64}$/.test(checksum))
        throw new Error("Latest compatible release "+match.version+" has no valid GitHub SHA-256 asset digest");
      match.checksum=checksum;
      delete match.digest;
      lastCheck=now;
      if (compareVersion(match.version,CURRENT)<=0) {
        promptAfterCheck = false;
        say("FGNG is up to date ("+CURRENT+"). Latest compatible release: "+match.version+".","good");
        return;
      }
      const mr=await fetch(MANIFEST_URL+"?v="+encodeURIComponent(match.version),{cache:"no-store",mode:"cors",credentials:"omit"});
      if (!mr.ok) throw new Error("CORS-enabled update manifest request failed (HTTP "+mr.status+")");
      match.url=validateManifest(await mr.json(),match,RAW_BASE,ASSET_NAME)+"?v="+encodeURIComponent(match.version);
      candidate=match;
      say("New compatible FGNG release available: "+match.version+". Review and download it when ready.","good");
      download.hidden=false;
      const askNow = Boolean(promptIfAvailable || promptAfterCheck);
      promptAfterCheck = false;
      if (askNow) void downloadUpdate(true);
    } catch(e) { promptAfterCheck=false; say("Update check failed: "+(e.message || e), "bad"); }
    finally { checking=false; check.disabled=false; }
  }
  async function downloadUpdate(fromGameStart) {
    if (!candidate) return;
    const p=candidate;
    const promptText = "New compatible FGNG version: "+p.version+".\n\nDo you want to download it now? The ELF must still be installed manually through Payload Manager.";
    if (!confirm(promptText)) {
      say("Update skipped. Your current version remains unchanged. You can still download it from this card.");
      return;
    }
    download.disabled=true; check.disabled=true;
    try {
      say("Downloading "+p.filename+"…");
      const r=await fetch(p.url,{cache:"no-store",mode:"cors",credentials:"omit"});
      if (!r.ok) throw new Error("ELF download failed (HTTP "+r.status+")");
      const data=new Uint8Array(await r.arrayBuffer());
      if (!data.length) throw new Error("Downloaded file is empty");
      const actual=sha256(data), expected=p.checksum.toLowerCase();
      if (actual!==expected) throw new Error("SHA-256 mismatch. Download rejected; no file was saved.");
      const blob=new Blob([data],{type:"application/octet-stream"});
      const href=URL.createObjectURL(blob), a=document.createElement("a");
      a.href=href; a.download=p.filename; document.body.appendChild(a); a.click(); a.remove();
      setTimeout(()=>URL.revokeObjectURL(href),60000);
      say("Checksum verified. The ELF download has started. Keep a backup of the current ELF, then upload this file in Payload Manager. Reload the FGNG payload and restart GTA VI.","good");
      download.hidden=true;
    } catch(e) { say("Update download failed: "+(e.message || e), "bad"); }
    finally { download.disabled=false; check.disabled=false; }
  }
  check.addEventListener("click",()=>checkUpdates(true, false));
  download.addEventListener("click",()=>downloadUpdate(false));
  const originalTake = window.take;
  if (typeof originalTake === "function") {
    let lastGameState = null, observedWaiting = false, promptedThisStart = false;
    window.take = function(j) {
      if (j && typeof j.game === "string") {
        const nextState = j.game;
        if (nextState === "waiting-for-game") {
          observedWaiting = true;
          promptedThisStart = false;
        } else if (!promptedThisStart && shouldPromptForGameStart(lastGameState, nextState, observedWaiting)) {
          promptedThisStart = true;
          void checkUpdates(true, true);
        }
        lastGameState = nextState;
      }
      return originalTake.call(this, j);
    };
  }
  checkUpdates(false, false);
  setInterval(()=>checkUpdates(false),60*60*1000);
  document.addEventListener("visibilitychange",()=>{if(!document.hidden) checkUpdates(false);});
})();
</script>
"""
src = src.replace("</style>", css + "\n</style>", 1)
panel = panel.replace("__FGNG_CURRENT_VERSION__", CURRENT_VERSION)
list_anchor = '  <div id="list"></div>\n  <section id="s-files">'
if src.count(list_anchor) != 1:
    raise SystemExit("unexpected FGNG web layout; expected one settings list followed by Console files")
src = src.replace(
    list_anchor,
    '  <div id="list"></div>\n' + credits + '\n' + panel + '\n  <section id="s-files">',
    1,
)
js = js.replace("__FGNG_CURRENT_VERSION__", CURRENT_VERSION)
src = src.replace("</body>", js + "\n</body>", 1)
HTML.write_text(src, encoding="utf-8")
print(f"Injected FGNG updater for {CURRENT_VERSION}, with automatic hourly GitHub release checks and SHA-256 verification.")
