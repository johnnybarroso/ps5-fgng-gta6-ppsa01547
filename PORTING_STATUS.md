# Porting and release status — GTA VI PPSA01547 01.003.001

## Community beta

A community beta release page is maintained in this repository. It packages the exact, unmodified ELF attached to upstream [Swordpdf/ps5-fgng PR #279](https://github.com/Swordpdf/ps5-fgng/pull/279); it is not an independent reimplementation or an official upstream release.

## Confirmed target

- Title ID: `PPSA01547`
- Content version: `01.003.001`
- Supplied wrapper SHA-256: `c6ffaa504ac5e046492fbe6d377453d26c5894fefafe715b6daceeac55a8f910`
- Embedded ELF SHA-256: `4b4a12b7cc5e6678d88c4705626dec9351d8d889faf7d177af5005986bb13a46`

The copyrighted game executable, wrapper and param.json are not distributed in this repository.

## Runtime register-import evidence

A read-only Probe V3 on a base PS5 running firmware 13.40 found process PID 148 and map base `0x00400000`. It read:
- Profile-relative register stub: `0x08EC78D0`; runtime address: `0x092C78D0`.
- Profile-relative register slot: `0x0A346B20`; runtime address: `0x0A746B20`.
- Stub bytes: `FF 25 4A F2 47 01`.
- Relative target: `0x0A746B20`, matching the expected slot.

The previously tried rebased candidate `0x08F0B8D0 / 0x0A38AAA0` was incorrect. The working package uses the unmodified upstream PR #279 ELF.

A user subsequently reported that this ELF worked on the target console. This repository has not archived a numeric FPS benchmark, lengthy stability run, or complete status/report bundle for that run.

## Compatibility and caveats

- Confirmed community report: base PS5, firmware 13.40, GTA VI `PPSA01547 01.003.001`.
- Do not infer compatibility with every PS5/PS5 Pro model or firmware.
- The upstream PR discussion includes a separate report of problems with this package; the maintainer asked that ShadowMountPlus be running. This beta therefore documents ShadowMountPlus as a recommended prerequisite for reproducing tests.
- The original author's PR #279 documents extensive validation on PS5 Pro firmware 13.00. That is upstream testing, not testing by this repository.

## Upstream contribution

The source profile and implementation are in [PR #279](https://github.com/Swordpdf/ps5-fgng/pull/279), authored by jamesst20. Further fixes should be submitted to that upstream PR/repository with console reports and reproduction steps. Do not duplicate upstream source or claim authorship of the FGNG engine/profile.

## Licensing and distribution

The binary packaged by this repository is the original unmodified upstream PR #279 ELF. FGNG is GPL-3.0-or-later. See the upstream [LICENSE](https://github.com/Swordpdf/ps5-fgng/blob/v1.0.0/LICENSE) and keep upstream author notices. No game executable, game assets, Lossless.dll or LSFG pack are included.
