# Porting status — GTA VI PPSA01547 01.003.001

## Confirmed input

- Title ID: `PPSA01547`
- Content ID: `EP1004-PPSA01547_00-GRANDTHEFTAUTO00`
- Content version: `01.003.001`
- Default language: `en-US`
- The supplied wrapper `eboot.bin` contains an SCE ELF64 x86-64 executable at byte offset `0x1A0`.
- Wrapper SHA-256: `c6ffaa504ac5e046492fbe6d377453d26c5894fefafe715b6daceeac55a8f910`.
- Embedded ELF SHA-256: `4b4a12b7cc5e6678d88c4705626dec9351d8d889faf7d177af5005986bb13a46`.

The game executable and `param.json` are not stored in this repository.

## Static analysis result

A first static pass of the pinned upstream GTA VI profile against the supplied target ELF found:
- 27 proof-site entries / 26 distinct signatures: 21 absent, four ambiguous, one unique exact match.
- The generated GTA VI patch-site scan did not provide a complete unambiguous mapping; only three source-address/signature groups had a unique exact match, with the remainder absent or ambiguous.

The exact-version third-party HEN cheat entry identifies `PPSA01547 01.003.001` / build `930.087.019` and supplies some cheat offsets and candidate cave ranges. These are leads only; they do not establish FGNG's presentation, pacing, buffer-registration, or GPU-resource hooks. See [the detailed static analysis](research/01.003.001-static-analysis.md).

## Important upstream distinction

Upstream PR [#243](https://github.com/Swordpdf/ps5-fgng/pull/243) accepts `PPSA01547` and `PPSA29660` as regional IDs for the same address set used by `PPSA38500` in the `01.002.001` build. That is not proof of compatibility with `01.003.001`.

## Blocking items

- Establish the exact runtime image base and offset conventions.
- Locate and semantically validate flip/display, pad, and buffer-registration hooks.
- Rebuild the PSSR/upscaler, GPU resource/budget, and frame-pacing profile.
- Identify and verify sufficiently large free caves for payload code, tables, settings UI and shared state.
- Produce target-only patch tables with expected bytes and no ambiguous writes.
- Build with the PS5 payload SDK, LLVM and PSBC toolchain.
- Validate on the exact console/firmware before publication.

## Release decision

**No runnable ELF or first release has been published.** Guessing or inheriting the old build's addresses risks writing into unrelated executable code. The profile remains `research_required`, and the GitHub release workflow must remain gated until the target profile and runtime validation are complete.
