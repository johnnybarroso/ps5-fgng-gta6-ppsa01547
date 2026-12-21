# FGNG GTA VI PPSA01547 01.003.001 — Community beta

This is an **unofficial community beta** packaging the exact, unmodified ELF attached to [Swordpdf/ps5-fgng PR #279](https://github.com/Swordpdf/ps5-fgng/pull/279).

## Assets

| Asset | Console | Description |
|---|---|---|
| `FGNG-GTA6-PPSA01547-01.003.001.elf` | PS5 / PS5 Pro | Upstream PR #279 ELF, unmodified |
| `SHA256SUMS.txt` | | SHA-256 checksum |
| Source code (zip / tar.gz) | | Community release repository source |

## Target

- GTA VI Title ID: `PPSA01547`
- Game version: `01.003.001`
- Reported successful community test: base PS5, firmware 13.40

The register import was verified by a read-only runtime probe. This does not constitute an FPS benchmark or broad stability certification.

## Requirements

A jailbroken PS5/PS5 Pro, an ELF loader on port 9021, and GTA VI `PPSA01547 01.003.001`.

The upstream PR discussion contains a report of problems with this package; the upstream maintainer asked the reporter to ensure ShadowMountPlus was running. Keep ShadowMountPlus active while testing this beta and attach `/data/ps5-fg-ng/report.zip` to any issue.

## Credits and source

- FGNG engine: [Swordpdf](https://github.com/Swordpdf) and [bsk193](https://github.com/bsk193).
- GTA VI `PPSA01547 01.003.001` profile/package: [PR #279](https://github.com/Swordpdf/ps5-fgng/pull/279), by [jamesst20](https://github.com/jamesst20).
- Official project and documentation: https://github.com/Swordpdf/ps5-fgng/

This is not an official FGNG release and is not endorsed by upstream maintainers, Rockstar Games, Take-Two or Sony. The upstream project is GPL-3.0-or-later; preserve its notices.
