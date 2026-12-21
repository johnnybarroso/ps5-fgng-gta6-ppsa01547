# FGNG — GTA VI PPSA01547 port

Community test and release workspace for **Grand Theft Auto VI**, Title ID `PPSA01547`, content version `01.003.001`.

> **Community beta — not an official FGNG release.** This repository packages the exact, unmodified ELF attached to [upstream PR #279](https://github.com/Swordpdf/ps5-fgng/pull/279). A tester reported successful operation on a **base PS5 with firmware 13.40**. Other configurations have not been established by this repository.

<p align="center">
  <a href="https://github.com/johnnybarroso/ps5-fgng-gta6-ppsa01547/releases/tag/v0.1.0-beta.1"><img src="https://img.shields.io/github/v/release/johnnybarroso/ps5-fgng-gta6-ppsa01547?include_prereleases&style=flat-square&label=community%20beta" alt="Latest community beta"></a>
  <a href="https://github.com/Swordpdf/ps5-fgng"><img src="https://img.shields.io/badge/upstream-FGNG-ff4fb8?style=flat-square" alt="Upstream FGNG"></a>
  <img src="https://img.shields.io/badge/target-GTA%20VI%2001.003.001-3fe0ff?style=flat-square" alt="GTA VI 01.003.001">
</p>

## Release v0.1.0-beta.1

This beta provides the upstream FGNG payload with a profile for GTA VI `PPSA01547 01.003.001`.

| Asset | Console | Description |
|---|---|---|
| **FGNG-GTA6-PPSA01547-01.003.001.elf** | PS5 / PS5 Pro | Unmodified upstream PR #279 ELF. Community test package; see compatibility notes below. |
| **SHA256SUMS.txt** | | SHA-256 checksum for the ELF. |
| **Source code (zip)** | | This repository at the beta tag. |
| **Source code (tar.gz)** | | This repository at the beta tag. |

Get the files from the **[latest community release](https://github.com/johnnybarroso/ps5-fgng-gta6-ppsa01547/releases/tag/v0.1.0-beta.1)**.

## Target and compatibility

| Field | Value |
|---|---|
| Game | Grand Theft Auto VI |
| Title ID | `PPSA01547` |
| Content version | `01.003.001` |
| Console tested by a community user | Base PS5 |
| Firmware tested by a community user | 13.40 |
| Upstream profile | [PR #279](https://github.com/Swordpdf/ps5-fgng/pull/279) |

A read-only Probe V3 on the target console confirmed the profile's register import:

| Field | Profile offset | Runtime address |
|---|---:|---:|
| `register_stub` | `0x08EC78D0` | `0x092C78D0` |
| `register_slot` | `0x0A346B20` | `0x0A746B20` |

The observed stub was `FF 25 4A F2 47 01`; its relative jump resolved to the expected slot. This validates the register-import location, not every frame-generation path or performance result.

## Requirements and installation

You need a jailbroken PS5 or PS5 Pro, an ELF loader listening on port 9021, and GTA VI at `PPSA01547 01.003.001`.

1. Close GTA VI.
2. Make sure the previous FGNG/ps5-mvfg payload is not simultaneously active. Follow the upstream project's instructions when replacing an older payload.
3. Load the ELF using your usual loader on port 9021 or configure it in your payload manager.
4. Start GTA VI.

**ShadowMountPlus:** upstream maintainers have asked users reporting problems with the PR #279 package to ensure ShadowMountPlus is running. Keep it active when testing this beta. See the [upstream PR discussion](https://github.com/Swordpdf/ps5-fgng/pull/279).

For settings, update procedures, payload behaviour and troubleshooting, follow the official [FGNG README](https://github.com/Swordpdf/ps5-fgng/blob/v1.0.0/README.md) and [v1.0.0 release notes](https://github.com/Swordpdf/ps5-fgng/releases/tag/v1.0.0). Do not assume every upstream v1.0.0 instruction or supported game version automatically applies to this community beta.

## What this beta is — and is not

- The distributed ELF is the exact unmodified binary attached to upstream PR #279; this repository does not claim authorship of the FGNG engine or GTA VI profile.
- The successful user test is on a base PS5 with firmware 13.40. It is not a broad compatibility certification.
- No FPS benchmark or long-duration stability result is published in this release.
- A separate user report in the upstream PR described problems with the same package; the maintainer recommended checking that ShadowMountPlus was running.
- This repository does not contain GTA VI game files, extracted executables, proprietary assets, Lossless Scaling files or generated LSFG packs.

## Upstream project and credits

The original **FGNG (FrameGen NextGeneration)** project is developed by [Swordpdf (Sword)](https://github.com/Swordpdf) and [bsk193](https://github.com/bsk193). The GTA VI `PPSA01547 01.003.001` profile and implementation in this beta come from [PR #279](https://github.com/Swordpdf/ps5-fgng/pull/279), authored by [jamesst20](https://github.com/jamesst20). Please direct code-level feedback and proposed fixes to the upstream project.

This repository is an independent community distribution/test page. It is not endorsed by Swordpdf, bsk193, Rockstar Games, Take-Two or Sony.

## Contributing this profile upstream

The intended route is to test and report against the existing [upstream PR #279](https://github.com/Swordpdf/ps5-fgng/pull/279), rather than duplicate the source or open a competing implementation. Include:
- console model (base PS5 / PS5 Pro);
- firmware;
- exact game Title ID and version;
- whether ShadowMountPlus was active;
- `/data/ps5-fg-ng/report.zip` and a concise description of the result.

The upstream maintainers decide whether and when the profile is merged or included in an official release.

## License

FGNG upstream is licensed under **GPL-3.0-or-later**. The distributed ELF is an unmodified upstream PR #279 build; preserve the upstream notices and consult the [upstream LICENSE](https://github.com/Swordpdf/ps5-fgng/blob/v1.0.0/LICENSE). Any original documentation or test material added here remains separately attributable to its authors.
