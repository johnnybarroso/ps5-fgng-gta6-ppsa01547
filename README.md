# FGNG — GTA VI PPSA01547 port

Independent community porting workspace for **Grand Theft Auto VI** Title ID `PPSA01547`, content version `01.003.001`.

> **Status: research / port in progress. No runnable FGNG frame-generation ELF is available. A separate no-write diagnostic ELF has been built for process-detection testing.**

## Upstream project and credits

This work is based on **FGNG (FrameGen NextGeneration)** by [Swordpdf (Sword)](https://github.com/Swordpdf) and [bsk193](https://github.com/bsk193). The upstream source is kept as a pinned Git submodule in `upstream/`, rather than copied or presented as original work.

All original FGNG architecture, code, shader work and prior contributions remain credited to their respective authors. See [upstream README](https://github.com/Swordpdf/ps5-fgng/blob/d0417f5a06980b3cebbaa4f03237d4f064930f72/README.md), [upstream LICENSE](https://github.com/Swordpdf/ps5-fgng/blob/d0417f5a06980b3cebbaa4f03237d4f064930f72/LICENSE), and the upstream documentation for the complete attribution and license notices.

This repository is an **unofficial, independent adaptation**. It is not endorsed by the upstream authors, Rockstar Games, Take-Two, or Sony.

## Target

| Field | Value |
|---|---|
| Game | Grand Theft Auto VI |
| Title ID | `PPSA01547` |
| Content ID | `EP1004-PPSA01547_00-GRANDTHEFTAUTO00` |
| Content version | `01.003.001` |
| Executable format | PS5 SCE ELF, x86-64 |

## Repository layout

- `upstream/`: pinned FGNG upstream source; initialize with `git clone --recurse-submodules`.
- `profiles/gta6/`: target metadata and validated patch-site profile.
- `tools/port/`: local-only executable extraction and profile validation helpers.
- `.github/workflows/`: metadata checks, a no-write diagnostic build, and the gated FGNG build workflow.

## Local executable analysis

Do **not** commit `eboot.bin`, extracted game ELFs, `param.json`, dumps, or other copyrighted game files. Keep them on your own machine.

Use the local helper to extract the embedded SCE ELF from your own game files:

```bash
python3 tools/port/extract_eboot_elf.py \
  --eboot /path/to/eboot.bin \
  --param /path/to/param.json \
  --out /tmp/gta6-ppsa01547-01003001.elf \
  --report /tmp/gta6-ppsa01547-01003001-report.json
```

The profile validator deliberately fails closed until every target-specific hook and patch site has an address and matching expected bytes:

```bash
python3 tools/port/validate_profile.py \
  --profile profiles/gta6/PPSA01547-01.003.001.json \
  --param /path/to/param.json \
  --elf /tmp/gta6-ppsa01547-01003001.elf
```

Never carry addresses or expected bytes over from `PPSA38500 01.002.001` without independently mapping and checking them against this executable.

## Diagnostic ELF (not frame generation)

A separate diagnostic payload is built by [Build diagnostic ELF](.github/workflows/build-diagnostic.yml). Download the `FGNG-GTA6-PPSA01547-DIAGNOSTIC` artifact from its [latest successful workflow run](https://github.com/johnnybarroso/ps5-fgng-gta6-ppsa01547/actions/workflows/build-diagnostic.yml). Load `FGNG-GTA6-PPSA01547-DIAGNOSTIC.elf` through your normal PS5 ELF loader. It sends a notification when loaded, then scans for an `eboot.bin` process whose app-info Title ID is `PPSA01547`; when found, it reports the PID and writes `/data/fgng-gta6-diagnostic.txt`.

**This is only a loader/process-detection test. It does not install FGNG, frame-generation hooks, or patches; it does not read or write GTA VI memory; it cannot confirm the installed content version at runtime.** It is safe to run before or after starting the game and can be stopped using your payload manager.

## Build

The FGNG build workflow is manual and gated. It requires a Linux x86-64 self-hosted GitHub Actions runner provisioned with the **same PS5 payload and PSBC toolchain documented upstream**. It will not emit an ELF while the profile is incomplete, target overlay files are missing, or validation has not passed.

See [PORTING_STATUS.md](PORTING_STATUS.md) for current blockers.

## License

The upstream FGNG code is GPL-3.0-or-later. Its license and notices are present in the pinned `upstream/` submodule. Any port-specific source added here must preserve the applicable upstream notices and license terms.
