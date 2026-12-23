# FGNG GTA VI — Multi-Version + LSFG4 Community Integration v1.0.0-lsfg4

This is an **unofficial community integration** combining the upstream FGNG project and LSFG4 backend with the GTA VI multi-version profile architecture.

It is not an official FGNG release and is not endorsed by the upstream maintainers, Rockstar Games, Take-Two or Sony.

## Highlights

- Integrates the upstream GTA VI multi-version profile architecture with the LSFG4 frame-generation backend.
- Adds three generator choices in FGNG Settings: **MOTION**, **FSR3** and **LOSSLESS**.
- Integrates the LSFG4 graph-pack loader and validation path.
- Updates the web settings interface and documentation to explain the LSFG4 pack requirement.
- Adds package-generation tooling, host-side tests and automated build/validation workflows.
- Preserves the upstream GTA VI version-aware profile selection.

## Required LSFG4 pack

To use **LOSSLESS**, the user must generate `lsfg4.ngp` from their own **Lossless Scaling 4.0** installation, using the documented pack-generation process, and copy it to:

```text
/data/ps5-fg-ng/lsfg4.ngp
```

The file must be present **before GTA VI starts**. FGNG checks for the pack during startup. If the pack is missing, invalid, incompatible or cannot be loaded, LSFG4 will not run; use MOTION/FSR3 as appropriate. The pack is not distributed with this release.

Full instructions: [docs/LSFG4.md](docs/LSFG4.md).

## Supported GTA VI profile combinations

The integrated multi-version architecture retains these upstream profile combinations:

- `PPSA38500` — `01.002.001`
- `PPSA01547` — `01.003.001`
- `PPSA38500` — `01.003.001`

The existence of a profile does not mean every combination has been tested end-to-end with LSFG4 on every console.

## Community validation

**Confirmed real-hardware test:** PS5 Slim, system firmware 13.40, GTA VI `PPSA01547 01.003.001`. The user reported the integrated build working successfully.

Automated build and validation workflows for the integration branch completed successfully. This is not a claim of universal compatibility or a benchmark for every display, firmware, game version or console model.

## Credits and contributions

- **Original FGNG project and LSFG4 backend:** [Swordpdf](https://github.com/Swordpdf) and [bsk193](https://github.com/bsk193).
- **GTA VI profile and multi-version architecture:** [jamesst20](https://github.com/jamesst20), through [PR #279](https://github.com/Swordpdf/ps5-fgng/pull/279) and [PR #281](https://github.com/Swordpdf/ps5-fgng/pull/281).
- **Community integration — Johnny Eugênio ([@johnnybarroso](https://github.com/johnnybarroso)):** integration of the upstream multi-version architecture with the LSFG4 backend; source reconciliation, generator integration, web interface adaptation, package handling, documentation, automated build/validation workflows and real-hardware QA.

The community integration does not claim authorship of the original FGNG engine, the upstream LSFG4 backend or the upstream multi-version architecture.

## Important notices

- This is an independent, unofficial community integration.
- No Lossless Scaling binaries, proprietary shaders, generated LSFG4 pack or GTA VI game files are included.
- Users must create their own LSFG4 pack from their own Lossless Scaling 4.0 installation.
- Preserve upstream notices. FGNG is licensed under GPL-3.0-or-later.
