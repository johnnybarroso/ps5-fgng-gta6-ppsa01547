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


# The generator's Python host test also models Generator as a borrowed two-option
# Stepper. Keep it numeric (0..2), just like the generated menu row.
replace_once(
    "tests/host/gametab_gen_test.py",
    '    "generator": (0x2DB6307E, ["MOTION", "FSR3"]),',
    "",
)
replace_once(
    "tests/host/gametab_gen_test.py",
    'NUMBER_ROWS = {"sharpen": (0, 100), "counter_box": (0, 100), "queue": (1, 4), "live_render": (0, 2)}',
    'NUMBER_ROWS = {"sharpen": (0, 100), "counter_box": (0, 100), "queue": (1, 4), "live_render": (0, 2), "generator": (0, 2)}',
)
replace_once(
    "tests/host/gametab_gen_test.py",
    '"BORROW_ROWS: the eighteen named rows"',
    '"BORROW_ROWS: the seventeen named rows"',
)
replace_once(
    "tests/host/gametab_gen_test.py",
    '"the 48 rows: 18 Steppers with names, 4 numbers, the rest toggles"',
    '"the 48 rows: 17 Steppers with names, 5 numbers, the rest toggles"',
)
replace_once(
    "tests/host/gametab_gen_test.py",
    '"one list per row, every option key once (66 options)"',
    '"one list per row, every option key once (64 options)"',
)
replace_once(
    "tests/host/gametab_gen_test.py",
    "consts[\"list_texts\"] == 66",
    "consts[\"list_texts\"] == 64",
)
replace_once(
    "tests/host/gametab_gen_test.py",
    "len(m[\"table\"]) - 66",
    "len(m[\"table\"]) - 64",
)
replace_once(
    "tests/host/gametab_gen_test.py",
    '"build: the 66 option texts counted"',
    '"build: the 64 option texts counted"',
)
replace_once(
    "tests/host/gametab_gen_test.py",
    '"build without lists: no option text, the rest as with them"',
    '"build without lists: no option text, the rest as with them"',
)
replace_once(
    "tests/host/gametab_gen_test.py",
    'len(set(r["list"] for r in plain if r["list"])) == 18 and len(set(used)) == len(used) == 66',
    'len(set(r["list"] for r in plain if r["list"])) == 17 and len(set(used)) == len(used) == 64',
)

# The upstream host test describes the original two-option borrowed Stepper.
# LOSSLESS is deliberately a numeric 0..2 row, so update the test's model and
# assertions to verify that it is NOT borrowing that two-option list.
replace_once(
    "tests/host/gametab_test.c",
    '    { "generator", 0x2db6307e, 2, 0, { 0x57d214fa, 0x85ed33f1 }, { "MOTION", "FSR3" } },\n',
    "",
)
replace_once(
    "tests/host/gametab_test.c",
    "listed == STEPPERS && STEPPERS == 18 && added == 10 && in_block == 6 && options == 66",
    "listed == STEPPERS && STEPPERS == 17 && added == 10 && in_block == 6 && options == 64",
)
replace_once(
    "tests/host/gametab_test.c",
    '''        EXPECT(row("render")->values && row("render")->values[0] == 0 && row("generator")->values &&
               row("generator")->values[0] == 0);''',
    '''        EXPECT(row("render")->values && row("render")->values[0] == 0);
        EXPECT(!row("generator")->list && !row("generator")->values &&
               row("generator")->min == 0 && row("generator")->max == 2);''',
)
replace_once(
    "tests/host/gametab_test.c",
    '''        const uint64_t t0 = text_object(0xca4db2f6), g0 = text_object(0x57d214fa); /* option 0 of each list */''',
    '''        const uint64_t t0 = text_object(0xca4db2f6); /* option 0 of Render Size */''',
)
replace_once(
    "tests/host/gametab_test.c",
    '''        EXPECT(g0 && !strcmp((const char *)mem + (q(g0 + 8) - GAME_BASE), "MOTION"));''',
    '''        EXPECT(!text_object(0x57d214fa) && !text_object(0x85ed33f1));''',
)
replace_once(
    "tests/host/gametab_test.c",
    '''    EXPECT(strstr(status, "game_menu_lists=18 rows show the game's Stepper with FGNG's names: preset 0x8b460a0e, mode 0x47a381f, "
                          "generator 0x2db6307e, ") && strstr(status, ", render 0x3726cccf, fps_counter 0x946b57e2, shadows 0xb3d8d3f0, ") && strstr(status, ", vi_dismember 0x6d126853\\n") &&
           !strstr(status, "more in NG's menu block, not on"));''',
    '''    EXPECT(strstr(status, "game_menu_lists=17 rows show the game's Stepper with FGNG's names: preset 0x8b460a0e, mode 0x47a381f, ") &&
           strstr(status, ", render 0x3726cccf, fps_counter 0x946b57e2, shadows 0xb3d8d3f0, ") &&
           strstr(status, ", vi_dismember 0x6d126853\\n") && !strstr(status, "more in NG's menu block, not on"));''',
)
replace_once(
    "tests/host/gametab_test.c",
    '''    EXPECT(strstr(status, "game_menu_lists=12 rows show the game's Stepper with FGNG's names: ") &&
           strstr(status, "render 0x3726cccf, fps_counter 0x946b57e2; 6 more in NG's menu block, not on (game_menu_block= says why)\\n") &&
           !strstr(status, "shadows 0x"));''',
    '''    EXPECT(strstr(status, "game_menu_lists=11 rows show the game's Stepper with FGNG's names: ") &&
           strstr(status, "render 0x3726cccf, fps_counter 0x946b57e2; 6 more in NG's menu block, not on (game_menu_block= says why)\\n") &&
           !strstr(status, "shadows 0x"));''',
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
