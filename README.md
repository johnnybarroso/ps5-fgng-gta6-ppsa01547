# FGNG — GTA VI multi-version community beta

Community release workspace for **Grand Theft Auto VI** using the multi-version profile build supplied by [upstream PR #281](https://github.com/Swordpdf/ps5-fgng/pull/281).

> **Unofficial community beta.** This repository redistributes the exact, unmodified ELF attached by the upstream author to PR #281. It is not an official FGNG release and is not endorsed by the upstream maintainers, Rockstar Games, Take-Two or Sony.

<p align="center">
  <a href="https://github.com/johnnybarroso/ps5-fgng-gta6-ppsa01547/releases/tag/v0.1.1-beta.1"><img src="https://img.shields.io/github/v/release/johnnybarroso/ps5-fgng-gta6-ppsa01547?include_prereleases&style=flat-square&label=community%20beta" alt="Latest community beta"></a>
  <a href="https://github.com/Swordpdf/ps5-fgng"><img src="https://img.shields.io/badge/upstream-FGNG-ff4fb8?style=flat-square" alt="Upstream FGNG"></a>
  <img src="https://img.shields.io/badge/game-GTA%20VI-3fe0ff?style=flat-square" alt="GTA VI">
</p>

## Latest release — v0.1.1-beta.1

This release replaces the single-profile PR #279 ELF distributed in [v0.1.0-beta.1](https://github.com/johnnybarroso/ps5-fgng-gta6-ppsa01547/releases/tag/v0.1.0-beta.1) with the upstream author's multi-version build attached to [PR #281](https://github.com/Swordpdf/ps5-fgng/pull/281).

| Asset | Description |
|---|---|
| **FGNG-GTA6-MULTI-VERSION-PROFILES.elf** | Exact, unmodified ELF from upstream PR #281 |
| **SHA256SUMS.txt** | SHA-256 calculated from the original extracted ELF during release publication |
| **Source code (zip)** | This community repository at the release tag |
| **Source code (tar.gz)** | This community repository at the release tag |

Download: **[v0.1.1-beta.1 release assets](https://github.com/johnnybarroso/ps5-fgng-gta6-ppsa01547/releases/tag/v0.1.1-beta.1)**.

**SHA-256 do ELF:**

```text
28d977f07c27ee8e922d7cd775714be3a36668d7bf33a8e9224f8daa7e569d0b
```

## Supported GTA VI title/version profiles

The upstream author states that this build supports all three combinations below. The loader identifies the game profile using the title and the version-specific register-import instruction shape.

| Title ID | Game version | Validation status in upstream PR #281 |
|---|---|---|
| `PPSA38500` | `01.002.001` | Tested on PS5 Pro, firmware 13.00 |
| `PPSA01547` | `01.003.001` | Tested on PS5 Pro, firmware 13.00 |
| `PPSA38500` | `01.003.001` | Offline profile-selection validation; no console test reported |

**Community test confirmation:** the PR #281 multi-version ELF distributed in `v0.1.1-beta.1` was also successfully tested by a community user on a **base PS5 running firmware 13.40** with GTA VI `PPSA01547 01.003.001`. This directly confirms the newer multi-version build on that console/firmware/game configuration. It does not establish compatibility with every PS5 model, firmware or title/version combination.

PR #281 is currently a proposal in the upstream repository and depends on PR #279. The attached build is being redistributed here as an unofficial community beta at the upstream author's direction; the upstream project has not yet merged this change.

## Requirements and installation

You need:
- A jailbroken PS5 or PS5 Pro.
- An ELF loader listening on port 9021.
- One of the GTA VI Title ID/version combinations listed above.

1. Close GTA VI.
2. Ensure an older FGNG/ps5-mvfg payload is not simultaneously active. Follow the upstream instructions when replacing an existing installation.
3. Send `FGNG-GTA6-MULTI-VERSION-PROFILES.elf` to your ELF loader on port 9021, or configure it in your payload manager.
4. Start GTA VI.

**ShadowMountPlus:** in the discussion of PR #279, the upstream maintainer advised a user reporting problems to ensure ShadowMountPlus was running. Keep it active when reproducing issues with these beta builds, and report whether it was running.

For settings, behaviour, troubleshooting and project updates, consult the official [FGNG repository](https://github.com/Swordpdf/ps5-fgng/), the [upstream v1.0.0 release](https://github.com/Swordpdf/ps5-fgng/releases/tag/v1.0.0), and the relevant [PR #279](https://github.com/Swordpdf/ps5-fgng/pull/279) / [PR #281](https://github.com/Swordpdf/ps5-fgng/pull/281) discussions. Do not assume every upstream v1.0.0 instruction automatically applies to this community beta.

## What this beta is — and is not

- The distributed ELF is the exact, unmodified binary attached to upstream PR #281; this repository does not claim authorship of the FGNG engine or the multi-version implementation.
- The three title/version combinations are stated as supported by the PR #281 author, but the console-validation status differs by combination; see the table above.
- The previous PR #279-only package remains available in release v0.1.0-beta.1 for reference.
- No new FPS benchmark or long-duration stability result for this community repository's own test of the PR #281 ELF is claimed here.
- This repository does not contain GTA VI game files, extracted game executables, proprietary assets, Lossless Scaling files or generated LSFG packs.

## Upstream project and credits

- Original **FGNG (FrameGen NextGeneration)** project: [Swordpdf (Sword)](https://github.com/Swordpdf) and [bsk193](https://github.com/bsk193).
- GTA VI `PPSA01547 01.003.001` profile: [PR #279](https://github.com/Swordpdf/ps5-fgng/pull/279), authored by [jamesst20](https://github.com/jamesst20).
- Multi-version loader/profile selection and the consolidated build: [PR #281](https://github.com/Swordpdf/ps5-fgng/pull/281), authored by [jamesst20](https://github.com/jamesst20).

This repository is an independent community distribution and test page. Please direct code-level feedback and proposed fixes to the upstream repository.

## Contributing test results

When reporting a result, include the console model (base PS5 / PS5 Pro), system firmware, exact game Title ID and version, whether ShadowMountPlus was active, and the contents of `/data/ps5-fg-ng/report.zip` when available. The upstream maintainers decide whether and when the changes are merged or included in an official release.

## License

The upstream FGNG project is licensed under **GPL-3.0-or-later**. The ELF distributed here is an unmodified upstream PR #281 build. Preserve the upstream notices and consult the [upstream LICENSE](https://github.com/Swordpdf/ps5-fgng/blob/v1.0.0/LICENSE). Original documentation and test notes in this repository remain attributable to their respective authors.
