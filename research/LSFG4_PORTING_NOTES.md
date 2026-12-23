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


## Additional read-only ELF inspection

- Re-ran the repository hygiene check and Python syntax checks successfully. Re-extracted the embedded ELF from the supplied wrapper and independently inspected its ELF64 / x86-64 program headers. The parser reports PS5 OS-specific ELF type `0xFE10`, entry `0x421AF60`, 14 program headers and 5 load segments.
- The target probe's read-only output is consistent with a failed registration-hook identification: the candidate address it tested does not contain the expected `FF 25 rel32` indirect-jump stub, and its candidate slot does not point back to that stub. The probe reports zero hook calls and no game writes.
- A raw byte scan of the ELF finds many indirect-jump patterns in executable data, including large regular thunk tables. A byte-pattern hit alone cannot identify the correct display-buffer registration import: the runtime address reported by the probe and the ELF's file/virtual-address mapping have not yet been reconciled. No candidate from that scan has been promoted to a patch site.
- The target probe's read-only result therefore remains insufficient to define `.register_stub` / `.register_slot`. Reusing the legacy values in `games/gta6/game.c` would be unsafe because that source profile is explicitly for `PPSA38500 01.002.001`.


## Host-test status (upstream main snapshot)

A focused host-test pass was attempted against the supplied upstream-main source snapshot, not against an LSFG4-integrated target build:

- Executed successfully in this pass: `fence_test`, `undo_test`, `hold_test`, `blackbox_test`, `uiscan_test`, `budget_test`, `hud_test`, and the `qr_test` binary (83 codes read back).
- Existing up-to-date targets: `gpu_test`, `place_test`, release `patch_test`, and release `gametab_test` were already present in the build tree; make did not rebuild them in this pass.
- The overall make invocation exceeded the environment's execution window while generating pause-image assets / running the QR decode follow-up. Therefore the full host suite is not recorded as passed.
- The LSFG4-specific `test_pack.js` requires local Lossless Scaling kit `.ngs` files and an optional owner-supplied `Lossless.dll`; those private inputs were not supplied to this test invocation. Running it without arguments is invalid and is not counted as a test result.


## Critical correction: PR #279 original profile vs. incorrectly rebased ELF

A later supplied package, `FGNG-GTA6-PPSA01547-01.003.001-PR279-CORRIGIDO.zip`, contains the original PR #279 ELF (SHA-256 `465435e0ec9376604746a3948af736df8b83a832133ffe5ba5ed8516311264e3`) and a console Probe V3 report. This evidence resolves the earlier apparent register-import blocker for the original PR #279 profile:

- Probe V3 observed mapbase `0x00400000`.
- Runtime register stub: `0x092C78D0`; image-relative offset `0x08EC78D0`.
- Runtime register slot: `0x0A746B20`; image-relative offset `0x0A346B20`.
- Stub bytes: `FF 25 4A F2 47 01`; resolved jump destination `0x0A746B20`.
- The slot contained `0x000000080053D8B0`; `target_matches_slot=yes`.

The previous rebased ELF in `FGNG-GTA6-PPSA01547-01.003.001-PACKAGE.zip` expected stub offset `0x08F0B8D0` and slot offset `0x0A38AAA0`. The supplied correction note explicitly identifies those rebased values as incorrect. Its ELF SHA-256 is `69d77ab724acaf89f6186e2f79e39e42688e80e628faf7f95d7fe57631705d2f`. Do not use or build upon that rebased artifact.

This corrects the earlier status interpretation: the register-import failure belongs to the incorrectly rebased artifact, not proof that the original PR #279 profile is wrong. Probe V3 confirms only this register import; it does not validate all hooks, LSFG4 integration, frame presentation, or stability. The original PR #279 ELF remains a separate FGNG/MOTION-FSR baseline, not an LSFG4 build.


## Source-lineage audit: LSFG4 branch versus GTA VI multi-version PR #281

The upstream source comparison establishes that the correct integration base is not the standalone PR #279 branch. PR #281 stacks on PR #279 and adds the multi-version loader architecture; it is the relevant GTA VI integration baseline.

Evidence from the upstream PR descriptions and source comparison:

- PR #281 is based on `jamesst20/ps5-fgng:restructure/version-folders` and contains the PPSA01547 / 01.003.001 profile in `games/gta6/01.003.001/`. It adds profile selection by the runtime register-import shape, title arrays, per-version patch sets and game tabs. Its console validation reports PPSA01547 01.003.001 selected by register slot `0xa746b20` on a PS5 Pro / firmware 13.00.
- The upstream `lsfg4` branch still has the older single-title `struct ng_game.title_id` model and a single `ng_game_gta6` registration. Its `loader/inject.c` does not contain PR #281's `version_of()` selection path. Its `games/games.c` and `games/patch_sets.c` likewise register only one profile.
- The LSFG4 branch does contain the runtime pack/graph implementation (`core/pack.c`, `gpu/ng_graph.c`, `common/ng_pack.h`) and changes the core/loader/Makefile. PR #281 contains the version-aware loader/profile changes but not the LSFG4 runtime backend.
- Therefore the integration is a two-parent source reconciliation: retain PR #281's multi-version architecture and target-specific 01.003.001 profile, then port the LSFG4 backend and its related core/loader/Makefile changes. Blindly replacing PR #281 files with `lsfg4` versions would regress title/version selection and could cause the wrong GTA VI profile to be selected.

Important target evidence:
- PR #281's version-selection report records the 01.003.001 register slot as runtime address `0xa746b20`, matching the supplied Probe V3 result (`target_matches_slot=yes`).
- PR #281 states that the profile was console-tested on PS5 Pro firmware 13.00. The user separately confirmed the original multi-version build on a base PS5 firmware 13.40. These are distinct test environments and should remain separately attributed.
- PR #281's own notes state that its maintainers had not yet run a full PSBC build for that branch; they reused the 1.0.0 core image and stubs while compiling the loader. A full build is therefore still required after merging LSFG4.

## Integration gates after source reconciliation

1. Start from the PR #281 multi-version branch, not the single-profile LSFG4 branch.
2. Port LSFG4 pack file format, validation, graph scheduling, GPU resource lifecycle, and MOTION fallback into the PR #281 code.
3. Preserve the `version_of()` logic and the 01.003.001 profile selection based on the confirmed register stub/slot shape.
4. Merge the version-aware game profile, patch table, Settings-tab generation, and tests without importing 01.002.001 addresses into the 01.003.001 profile.
5. Run all host tests, including LSFG4 pack/graph tests and PR #281's version-selection tests, then build the full PS5 core, shaders, stubs and loader with the exact toolchain.
6. Inspect the resulting ELF and verify it includes both the multi-version profile selector and LSFG4 backend. Console QA remains required for generated-frame presentation, pacing, memory headroom and stability on the user's base PS5 / 13.40.


## File-level merge audit

The upstream comparison identifies five files modified by both PR #281 and the LSFG4 branch:

| File | Required reconciliation |
|---|---|
| `Makefile` | Keep PR #281's two versioned game profiles, patch tables, game tabs and `versions_test`; add LSFG4 pack/graph sources and host tests from `lsfg4`. |
| `core/show.c` | Preserve LSFG4's graph/stat presentation while retaining PR #281's profile-aware game identification/report data. |
| `loader/extras.c` | Keep the version-aware title list and per-title PS Patch System path from PR #281; retain LSFG4 pack diagnostics and timeline reporting. |
| `loader/screen.c` | Retain LSFG4 pack status/telemetry while preserving the version-specific game profile comments and screen pacing logic. |
| `tests/host/extras_test.c` | Merge the new profile/title reporting expectations with the LSFG4 report/pack fields; neither side's test coverage can be dropped. |

Other non-overlapping but required PR #281 files include `common/ng_game.h`, `loader/inject.c`, `loader/patch.c`, `loader/gametab.c`, `games/games.c`, `games/gametabs.c`, `games/patch_sets.c`, the versioned `games/gta6/01.003.001/` profile and the version-selection host test. LSFG4-only runtime additions include `common/ng_pack.h`, `core/pack.c`, `gpu/ng_graph.c/.h`, `tools/ngpack.py` and their host tests.

A source-only line comparison confirms that the LSFG4 branch's `common/ng_game.h` still has a singular `title_id`; PR #281 changes this ABI to `title_ids[NG_GAME_TITLES]`. This is a structural API change, not a textual conflict that can be resolved by simply taking one file. All users of `title_id` must be migrated consistently, and `version_of()` must remain the authoritative profile selector.

## Current status

Research and branch setup only. No target-specific hook or patch has been marked verified, no production ELF has been built, and no successful LSFG4 frame-presentation test is claimed.
