# Porting helpers

These utilities run locally against game files that you already own. Do not place those files in this repository.

## Extract the SCE ELF

```bash
python3 tools/port/extract_eboot_elf.py --eboot /local/path/eboot.bin --param /local/path/param.json --out /tmp/gta6.elf --report /tmp/gta6-report.json
```

The helper checks the Title ID and content version before extracting the unique embedded ELF64 x86-64/SCE executable. It does not decrypt a SELF or change the original wrapper.

## Validate the target profile

```bash
python3 tools/port/validate_profile.py --profile profiles/gta6/PPSA01547-01.003.001.json --param /local/path/param.json --elf /tmp/gta6.elf
```

Validation remains blocked until every required patch group is mapped, patch-site expected bytes match the target ELF, and the profile is reviewed and marked `verified`.
