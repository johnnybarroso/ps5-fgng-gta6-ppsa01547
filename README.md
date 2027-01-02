# FGNG GTA VI — Multi-Version + LSFG4 Community Integration

Community integration of **FGNG (FrameGen NextGeneration)** for **Grand Theft Auto VI**, combining the upstream GTA VI multi-version profile architecture with the LSFG4 frame-generation backend.

> **Unofficial community integration.** This is not an official FGNG release and is not endorsed by the upstream maintainers, Rockstar Games, Take-Two or Sony.

<p align="center">
  <a href="https://github.com/johnnybarroso/ps5-fgng-gta6-ppsa01547/releases/tag/v1.0.0-lsfg4"><img src="https://img.shields.io/github/v/release/johnnybarroso/ps5-fgng-gta6-ppsa01547?include_prereleases&style=flat-square&label=community%20release" alt="Latest community release"></a>
  <a href="https://github.com/Swordpdf/ps5-fgng"><img src="https://img.shields.io/badge/upstream-FGNG-ff4fb8?style=flat-square" alt="Upstream FGNG"></a>
  <img src="https://img.shields.io/badge/game-GTA%20VI-3fe0ff?style=flat-square" alt="GTA VI">
</p>

## Latest community release — v1.0.0-lsfg4

This release combines:
- The upstream FGNG project and LSFG4 backend by the original FGNG contributors.
- GTA VI multi-version profile selection from [upstream PR #281](https://github.com/Swordpdf/ps5-fgng/pull/281).
- The independent community integration that brings the multi-version architecture and LSFG4 backend together.

**Download:** [v1.0.0-lsfg4 release](https://github.com/johnnybarroso/ps5-fgng-gta6-ppsa01547/releases/tag/v1.0.0-lsfg4).

## LSFG4 setup — required

**To use Lossless Scaling 4.0, you must generate the `lsfg4.ngp` pack on a Windows/Linux PC using your own Lossless Scaling 4.0 installation, then copy that file to the PS5 at:**

```text
/data/ps5-fg-ng/lsfg4.ngp
```

The pack must be present **before GTA VI starts**, because FGNG checks for it during startup. Without a valid pack, select another generator or use the normal MOTION fallback.

See the complete [LSFG4 pack generation and installation guide](docs/LSFG4.md).

## Generator options

The FGNG settings menu provides:
- **MOTION** — FGNG's original motion-based frame generation.
- **FSR3** — AMD FSR 3 frame generation.
- **LOSSLESS** — Lossless Scaling Frame Generation 4.0, using the `lsfg4.ngp` pack.

The web settings interface also identifies the LSFG4 pack requirement and its exact destination.

## Built-in release updater

The FGNG Updater card checks the repository's GitHub Releases automatically when the settings page opens, when it returns to the foreground, once per hour while it remains open, and when GTA VI starts while the page is open and active. The game-start prompt is driven by the loader's local game-state API and runs in the browser; it cannot appear when the settings page is closed or backgrounded. If a compatible update is found at game start, the page asks whether to download it. The updater looks for the exact ELF asset for GTA VI `PPSA01547 01.003.001`, compares the release tag with the version embedded in the installed build, and verifies the downloaded file against GitHub's SHA-256 asset digest before saving it.

The release workflow mirrors the verified ELF and a profile/checksum manifest to the public `updates` branch. The browser downloads from `raw.githubusercontent.com` (rather than the GitHub release-asset redirect), then checks the file against both the manifest and GitHub's release digest. The updater **does not install or replace the payload automatically**. After a verified download, back up the current ELF, install the downloaded file through Payload Manager, reload FGNG, and restart GTA VI. The existing `v1.0.0-lsfg4` release predates this updater, so the first release containing it must be installed manually once; automatic update checks apply from that build onward. If the web settings page is closed or the console is offline, no background polling occurs.

## Supported GTA VI profiles

The multi-version profile architecture supports the combinations defined by upstream PR #281:

| Title ID | Game version |
|---|---|
| `PPSA38500` | `01.002.001` |
| `PPSA01547` | `01.003.001` |
| `PPSA38500` | `01.003.001` |

Profile support is distinct from end-to-end LSFG4 hardware validation. The community's confirmed test for this integration is **PS5 Slim, firmware 13.40, GTA VI `PPSA01547 01.003.001`**. The user reported the integration working successfully on real hardware. This does not establish validation for every console, firmware, display or game-version combination.

## Installation

1. Use a jailbroken PS5 with a compatible ELF loader.
2. Generate your own `lsfg4.ngp` pack following [docs/LSFG4.md](docs/LSFG4.md).
3. Copy the pack to `/data/ps5-fg-ng/lsfg4.ngp`.
4. Close GTA VI, load the community integration ELF, and then start the game.
5. Open FGNG Settings and choose **LOSSLESS** in the Generator option.

If the pack is missing, invalid or incompatible, LSFG4 cannot run. See the guide for pack requirements, diagnostics and fallback behaviour.

## Credits and attribution

- **Original FGNG project and LSFG4 backend:** [Swordpdf](https://github.com/Swordpdf) and [bsk193](https://github.com/bsk193).
- **GTA VI profile and multi-version architecture:** [jamesst20](https://github.com/jamesst20), through [PR #279](https://github.com/Swordpdf/ps5-fgng/pull/279) and [PR #281](https://github.com/Swordpdf/ps5-fgng/pull/281).
- **Community integration — Johnny Eugênio ([@johnnybarroso](https://github.com/johnnybarroso)):** integration of the upstream multi-version architecture with the LSFG4 backend; source reconciliation, generator integration, web interface adaptation, package handling, documentation, automated build/validation workflows and real-hardware QA.

This repository does not claim authorship of the original FGNG engine, the upstream LSFG4 backend or jamesst20's multi-version architecture. The community contribution is the integration of those components.
The read-only Credits section is displayed at the top of the existing FGNG Settings web interface. It adds no tab and no configurable option. The native in-game settings rows are left unchanged; the port does not create fake settings to display attribution.

## Upstream references

- [FGNG upstream repository](https://github.com/Swordpdf/ps5-fgng)
- [Upstream LSFG4 release](https://github.com/Swordpdf/ps5-fgng/releases/tag/v1.0.0)
- [GTA VI profile PR #279](https://github.com/Swordpdf/ps5-fgng/pull/279)
- [GTA VI multi-version PR #281](https://github.com/Swordpdf/ps5-fgng/pull/281)

## Reporting issues

Include your PS5 model, system firmware, GTA VI Title ID/version, selected generator, display refresh-rate capabilities, whether the `lsfg4.ngp` file was present before the game started, and `/data/ps5-fg-ng/report.zip` when available.

## License

The upstream FGNG project is licensed under **GPL-3.0-or-later**. Preserve the upstream copyright and license notices. This independent community integration is not an official upstream release.
