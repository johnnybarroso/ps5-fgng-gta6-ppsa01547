#!/usr/bin/env python3
"""Give LSFG4 its own Generator value without changing MOTION or FSR3.

Run after the LSFG4 + GTA VI multi-version source merge. The web settings page and
the in-game menu are both generated from switches/switches.def.
"""
from pathlib import Path
import subprocess
import sys

def replace_once(path, old, new):
    p = Path(path)
    s = p.read_text(encoding="utf-8")
    count = s.count(old)
    if count != 1:
        raise SystemExit(f"{path}: expected exactly one target, found {count}: {old!r}")
    p.write_text(s.replace(old, new), encoding="utf-8")

replace_once(
    "switches/switches.def",
    'NG_SWITCH(generator,   USER,  0, 0,   1, 0, "Generator: 0 = MOTION, 1 = FSR3")',
    'NG_SWITCH(generator,   USER,  0, 0,   2, 0, "Generator: 0=MOTION, 1=FSR3, 2=LOSSLESS")',
)
replace_once(
    "switches/switches.def",
    """NG_MENU(generator, "Generator", "How the added frames are made. FSR3 uses the least GPU time.", "0:MOTION|1:FSR3", LIVE)""",
    """NG_MENU(generator, "Generator", "0 MOTION; 1 FSR3; 2 LOSSLESS (LSFG 4.0).", "", LIVE)""",
)
replace_once(
    "core/show.c",
    "    const int pack_on = setting != 1;\n",
    "    const int pack_on = setting == 2;\n",
)
replace_once(
    "core/show.c",
    " *            (core/fsr3.c). When FSR3 cannot run here: MOTION. In MOTION's place, while MOTION is the setting: the\n"
    " *            pack (core/pack.c) when its file was there at the start and it can run. There is no setting for it (struct\n"
    " *            ng_shared has no room for one): the file is the switch, and Generator = FSR3 is FSR3 as ever, so the\n"
    " *            game's own Generator row goes between the two while the game runs. Without the file nothing here changes\n",
    " *            (core/fsr3.c). When FSR3 cannot run here: MOTION. LOSSLESS (setting 2) selects the pack (core/pack.c);\n"
    " *            if its file is absent or it cannot run, MOTION is the fallback. MOTION (setting 0) never selects the pack.\n"
    " *            The setting is live, so the game's Generator row can switch among all three while the game runs.\n",
)
replace_once(
    "tests/host/switch_test.c",
    '    EXPECT(set(&cfg, "queue", "0") == -3);\n',
    '    EXPECT(set(&cfg, "queue", "0") == -3);\n'
    '    EXPECT(set(&cfg, "generator", "2") == 0 && cfg.generator == 2);\n'
    '    EXPECT(set(&cfg, "generator", "3") == -3 && cfg.generator == 2);\n'
    '    EXPECT(set(&cfg, "generator", "0") == 0 && cfg.generator == 0);\n',
)
replace_once(
    "core/pack.c",
    " * The file is the switch: there as the game starts, the pack makes the added frames wherever the setting Generator\n"
    " * is MOTION, in MOTION's place; with Generator = FSR3 it rests and FSR3 runs, so the game's own Generator row goes\n"
    " * between the two while the game runs. No file: nothing of this file does anything.\n",
    " * The file must be present when the game starts. Generator = LOSSLESS selects this pack; Generator = MOTION runs\n"
    " * the original MOTION generator, and Generator = FSR3 runs FSR3. If LOSSLESS cannot run, MOTION is the fallback.\n"
    " * The game's Generator row can switch among all three while the game runs. No file: LOSSLESS falls back to MOTION.\n",
)
replace_once(
    "docs/LSFG4.md",
    "5. In the game: Settings > FGNG Settings > Generator = MOTION. With the pack in place LSFG 4 makes the added frames\n"
    "   wherever MOTION would. Generator = FSR3 is FSR3 as always, so the Generator row switches between the two while\n"
    "   the game runs.\n",
    "5. In the game or the phone settings page: set Generator = LOSSLESS. Generator = MOTION selects the original MOTION\n"
    "   generator, and Generator = FSR3 selects FSR3. The setting is live, so you can switch among all three while the\n"
    "   game runs. If the LOSSLESS pack is missing or cannot run, FGNG falls back to MOTION.\n",
)
# The upstream GTA VI profiles borrow a two-option game list for Generator. LOSSLESS
# adds a third value, so that borrowed list is no longer valid. Keep Generator as
# a numeric 0..2 row and show its three meanings in the row description instead.
for version in ("01.002.001", "01.003.001"):
    replace_once(
        Path("games/gta6") / version / "gametab.py",
        '    "generator": 0x2DB6307E, ',
        '',
    )

# switches.def is the source of truth for both generated in-game settings tables.
# Regenerate each supported GTA VI profile before host tests and payload compilation.
for version in ("01.002.001", "01.003.001"):
    game_dir = Path("games/gta6") / version
    subprocess.run(
        [sys.executable, "tools/gen_gametab.py", "switches/switches.def", str(game_dir), str(game_dir / "gametab_gen.c")],
        check=True,
    )

print("LSFG4 Generator selector: MOTION=0, FSR3=1, LOSSLESS=2")
