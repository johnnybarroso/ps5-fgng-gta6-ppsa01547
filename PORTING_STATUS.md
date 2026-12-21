# Porting and release status — GTA VI multi-version FGNG build

## Current community release

- Release: `v0.1.1-beta.1` (unofficial community beta).
- Binary source: exact, unmodified ELF attached to [Swordpdf/ps5-fgng PR #281](https://github.com/Swordpdf/ps5-fgng/pull/281).
- Previous package: [v0.1.0-beta.1](https://github.com/johnnybarroso/ps5-fgng-gta6-ppsa01547/releases/tag/v0.1.0-beta.1), which contains the earlier single-profile PR #279 ELF.
- Upstream status: PR #281 is open and depends on PR #279; this repository's release is not an official upstream release.

## Title/version combinations

The PR #281 author states that the consolidated build supports:

| Title ID | Game version | Evidence reported in PR #281 |
|---|---|---|
| `PPSA38500` | `01.002.001` | Console-tested on PS5 Pro, firmware 13.00 |
| `PPSA01547` | `01.003.001` | Console-tested on PS5 Pro, firmware 13.00 |
| `PPSA38500` | `01.003.001` | Offline profile-selection validation; not console-tested in the PR |

The loader selects among profiles by checking the six-byte register-import jump shape against the candidate version profiles.

## Community test evidence

A read-only Probe V3 previously ran on a base PS5 with firmware 13.40 against GTA VI `PPSA01547 01.003.001` and found:
- Profile-relative register stub: `0x08EC78D0`; runtime address: `0x092C78D0`.
- Profile-relative register slot: `0x0A346B20`; runtime address: `0x0A746B20`.
- Stub bytes: `FF 25 4A F2 47 01`.
- Relative target: `0x0A746B20`, matching the expected slot.

The user subsequently confirmed that the newer PR #281 multi-version ELF distributed in `v0.1.1-beta.1` also works on this same base PS5 / firmware 13.40 / `PPSA01547 01.003.001` configuration. This is a direct community test of the multi-version build on the target setup. It does not establish compatibility with every PS5 model, firmware or title/version combination.

## Compatibility caveats

- Do not infer compatibility with every PS5/PS5 Pro model or firmware.
- In the PR #279 discussion, the upstream maintainer advised a user who reported problems to ensure ShadowMountPlus was running. Record whether it was active when testing.
- No new FPS benchmark or long-duration stability report for the PR #281 ELF has been independently recorded by this repository.

## Upstream contribution and attribution

- GTA VI `PPSA01547 01.003.001` profile: [PR #279](https://github.com/Swordpdf/ps5-fgng/pull/279), authored by jamesst20.
- Multi-version loader/profile selection: [PR #281](https://github.com/Swordpdf/ps5-fgng/pull/281), authored by jamesst20.
- Original FGNG project: [Swordpdf/ps5-fgng](https://github.com/Swordpdf/ps5-fgng/), with contributions from Swordpdf and bsk193.

## Licensing and distribution

The binary is redistributed unchanged from the upstream PR #281 attachment. FGNG is GPL-3.0-or-later. Preserve the upstream notices and consult the upstream [LICENSE](https://github.com/Swordpdf/ps5-fgng/blob/v1.0.0/LICENSE). This repository does not distribute game executables, game assets, Lossless.dll or LSFG packs.
