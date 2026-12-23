# LSFG 4 integration — PPSA01547 01.003.001

## Scope and safety

This is an experimental porting track for GTA VI `PPSA01547 01.003.001` on a base PS5 / firmware 13.40. The stable `main` branch and published community releases are not changed by this work.

Do not copy GTA VI addresses or patch bytes from `PPSA38500 01.002.001`. Do not commit `eboot.bin`, `param.json`, Lossless Scaling binaries, extracted shaders, or a generated `lsfg4.ngp` pack. Preserve FGNG's GPL-3.0-or-later notices and upstream attribution.

## Inputs already supplied in the conversation

- `param.json`: `titleId=PPSA01547`, `contentVersion=01.003.001`, `contentId=EP1004-PPSA01547_00-GRANDTHEFTAUTO00`.
- `eboot.bin`: 194,873,497 bytes; wrapper SHA-256 `c6ffaa504ac5e046492fbe6d377453d26c5894fefafe715b6daceeac55a8f910`.
- Embedded ELF: starts at `0x1A0`, 194,873,081 bytes; SHA-256 `4b4a12b7cc5e6678d88c4705626dec9351d8d889faf7d177af5005986bb13a46`.
- The user also supplied PS5 logs, probe outputs, reports, and settings files. The files remain local to the analysis environment and are not copied into this repository.

## Evidence from the supplied runtime material

- `ps5-lsfg-ok.txt` contains the line `LSFG backend initialized inside the game`, and `ps5-lsfg-dbg.txt` records compute-pipeline creation and shader compilation. However, the supplied `report.txt` identifies that run as a separate `ps5-fg one payload` build for `PPSA38500 01.002.001`, using `Lossless.dll: Lossless Scaling 3.2.2.0`. It is not evidence that FGNG's LSFG4 backend was integrated or that LSFG4 frames were presented correctly on the target `PPSA01547 01.003.001`.
- The FGNG LSFG4 builder snapshot in the supplied source tree identifies its expected DLL as file version `3.3.0.0`. The separate 3.2.2.0 test must not be treated as validation of the FGNG LSFG4 pack path.
- The supplied `status.txt` reports `state=stopped` and `why=the register import is not where version 01.003.001 has it`. The associated register-probe output shows the expected stub/slot signature did not match at the tested candidate address. This is a GTA VI target-profile blocker, distinct from LSFG shader/backend initialization.
- The repository's target profile remains `research_required`, with no verified patch sites and no runtime image base. This is intentional; it must not be marked verified until the complete profile is validated.

## Upstream implementation snapshot supplied

The uploaded `ps5-fgng-main.zip` contains an FGNG source snapshot (archive commit marker `d0417f5a06980b3cebbaa4f03237d4f064930f72`) with an LSFG4 builder and related LSFG4 source/data. Its GTA VI game profile in `games/gta6/game.c` is for `PPSA38500 01.002.001`. It is useful for understanding the integration architecture, but its GTA VI offsets and patch table are not valid evidence for `PPSA01547 01.003.001`.

## Porting sequence

1. Reconcile the latest target-build register probe with the target ELF and runtime mapping. Resolve the import/stub/slot identification before enabling any game hook.
2. Audit the supplied LSFG4 implementation against the exact upstream revision and document the minimal engine-side changes required in this repository.
3. Port only the LSFG4 backend/pack-loading path, keeping the existing MOTION and FSR3 paths available and preserving a safe fallback when the pack is absent or invalid.
4. Build and run host-side tests and static validation. Do not publish an ELF as compatible until the target profile, hooks, and runtime checks pass on the exact title/version.
5. Validate on the user's base PS5 / firmware 13.40. Record backend state, generated-frame counters, presentation/pacing, stability, and the exact Lossless.dll version used to create the private pack.


## Reproducible checks completed during this porting pass

- The target wrapper was parsed with `tools/port/extract_eboot_elf.py` from the supplied source package. It found exactly one valid x86-64 PS5 ELF at wrapper offset `0x1A0`; extracted size is `194873081` bytes and SHA-256 is `4b4a12b7cc5e6678d88c4705626dec9351d8d889faf7d177af5005986bb13a46`.
- `tools/port/check_project.py`: passed. `tools/port/extract_eboot_elf.py` and `tools/port/validate_profile.py`: Python syntax compilation passed.
- `docs/builder/ngbuilder.js` and `docs/builder/lsfg4-data.js`: Node.js syntax checks passed. These are builder syntax checks only; they do not validate a private pack or the console runtime.
- `tools/port/validate_profile.py` correctly refused the target profile because its status is still `research_required`. This is the intended fail-closed release gate, not a test failure.
- No PS5 payload SDK / PSBC toolchain is available in the current build environment. No target ELF has been compiled in this pass.

## Current status

Research and branch setup only. No target-specific hook or patch has been marked verified, no production ELF has been built, and no successful LSFG4 frame-presentation test is claimed.
