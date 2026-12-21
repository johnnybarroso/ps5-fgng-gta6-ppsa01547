# FGNG GTA VI multi-version profiles — Community beta v0.1.1-beta.1

This is an **unofficial community beta** packaging the exact, unmodified ELF attached by the upstream author to [Swordpdf/ps5-fgng PR #281](https://github.com/Swordpdf/ps5-fgng/pull/281).

This build supersedes the single-profile PR #279 package distributed as [v0.1.0-beta.1](https://github.com/johnnybarroso/ps5-fgng-gta6-ppsa01547/releases/tag/v0.1.0-beta.1). The previous release is preserved.

## What's new

- One ELF supports three GTA VI Title ID/version combinations:
  - `PPSA38500` — `01.002.001`
  - `PPSA01547` — `01.003.001`
  - `PPSA38500` — `01.003.001`
- The loader selects the profile by matching the version-specific register-import instruction shape in the running game.
- The upstream author specifically recommended this consolidated build for the community release.

## Assets

| Asset | Platform | Description |
|---|---|---|
| `FGNG-GTA6-MULTI-VERSION-PROFILES.elf` | PS5 / PS5 Pro | Unmodified ELF attached to upstream PR #281 |
| `SHA256SUMS.txt` | | SHA-256 generated from the extracted original ELF during this workflow |
| Source code (zip / tar.gz) | | This community repository at tag `v0.1.1-beta.1` |

## Validation status reported by the upstream author

- `PPSA01547 01.003.001`: tested on PS5 Pro, firmware 13.00; frame generation and both FGNG tabs reported working.
- `PPSA38500 01.002.001`: tested on PS5 Pro, firmware 13.00; frame generation, both FGNG tabs, close fix and VI-Patch rows reported working.
- `PPSA38500 01.003.001`: offline profile-selection validation only; no console test reported in PR #281.

A community user previously tested the separate PR #279 ELF successfully on a base PS5, firmware 13.40, with `PPSA01547 01.003.001`. This does **not** establish that the new PR #281 ELF has been tested on that exact console/firmware combination.

## Requirements

A jailbroken PS5/PS5 Pro, an ELF loader on port 9021, and one of the three GTA VI Title ID/version combinations listed above.

In the PR #279 discussion, the upstream maintainer advised a user reporting problems to ensure ShadowMountPlus was running. Keep it active when reproducing issues with this beta and include whether it was active in any report. Attach `/data/ps5-fg-ng/report.zip` when available.

## Upstream status

PR #281 is an open upstream proposal that depends on PR #279; it is not yet an official merged release. This community release distributes the exact build attached by the PR #281 author, with full attribution.

## Credits

- Original FGNG project: [Swordpdf](https://github.com/Swordpdf) and [bsk193](https://github.com/bsk193).
- GTA VI profile for `PPSA01547 01.003.001`: [PR #279](https://github.com/Swordpdf/ps5-fgng/pull/279), by [jamesst20](https://github.com/jamesst20).
- Multi-version profile selection and consolidated build: [PR #281](https://github.com/Swordpdf/ps5-fgng/pull/281), by [jamesst20](https://github.com/jamesst20).

This is not an official FGNG release and is not endorsed by the upstream maintainers, Rockstar Games, Take-Two or Sony. The upstream project is GPL-3.0-or-later; preserve its notices.
