# Porting status — GTA VI PPSA01547 01.003.001

## Confirmed input

The user-provided `param.json` identifies:
- Title ID: `PPSA01547`
- Content ID: `EP1004-PPSA01547_00-GRANDTHEFTAUTO00`
- Content version: `01.003.001`

The supplied `eboot.bin` is 194,873,497 bytes. Its SHA-256 is recorded in the target profile. A valid SCE ELF64 / x86-64 image (ELF type `0xFE10`) begins at wrapper offset `0x1A0`.

**The game executable and `param.json` are not stored in this repository.** The SHA-256 and metadata are identifiers only; they do not contain game data.

## Upstream baseline

- Repository: https://github.com/Swordpdf/ps5-fgng
- Pinned source commit: `d0417f5a06980b3cebbaa4f03237d4f064930f72`
- Upstream is linked as the `upstream/` Git submodule.
- Original credits and license remain with the upstream authors and contributors. See the upstream README and LICENSE.

## Porting work still required

The upstream GTA VI profile targets a different title/version (`PPSA38500 / 01.002.001`). This port must independently establish and validate:
- executable image base and address translation;
- flip/pacing, pad and register hooks;
- safe caves, slots and image bounds;
- PSSR/upscaler and frame-budget sites;
- settings-menu table/caves and generated tables;
- every expected byte signature and replacement sequence.

No old-version address is accepted merely because it lies inside the new image.

## Build gate

The build workflow is intentionally blocked while the profile status is `research_required`, patch sites are empty, or the target overlay is incomplete. It also requires a Linux x86-64 self-hosted runner with the upstream PS5 payload SDK, LLVM 21, PSBC, glslang and SPIR-V tools.

The game files must be placed locally on that runner under `GTA6_INPUT_DIR` (containing `eboot.bin` and `param.json`). They must never be committed or uploaded as repository artifacts.

Current result: project repository and CI scaffolding are prepared; **no runnable target ELF has been built or validated yet**.
