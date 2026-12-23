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


# The LSFG4 upstream used generator=2 for an older pack and migrated it to MOTION.
# This integration deliberately reclaims 2 as LOSSLESS, so the settings-file schema
# must move to v6 and preserve generator=2 rather than rewriting the player's choice.
replace_once(
    "loader/preset.h",
    """ * whose first-run file had every line active; one of version 2 or before has the setting report of before, a request
 * for one report; one of version 3 or before has web_qr's line as the loader set it back to 0; one of version 4 or
 * before may have generator=2, LSFG, which NG no longer has (ng_settings_migrate) */
#define NG_SETTINGS_MARK "# NG settings file version "
/* a version after 5: each rule of ng_settings_migrate names the versions it takes (report before 3, web_qr before 4,
 * generator before 5) */
#define NG_SETTINGS_VERSION 5
#define NG_SETTINGS_MARK_LINE NG_SETTINGS_MARK "5. A line behind # follows NG's default, also a later one. Keep this line.\\n" """,
    """ * whose first-run file had every line active; version 2 or before has the old report setting, and version 3 or
 * before has the old web_qr behavior. Generator=2 is retained as LOSSLESS (LSFG 4.0) in this LSFG4 build. */
#define NG_SETTINGS_MARK "# NG settings file version "
/* a version after 6: report before 3 and web_qr before 4 are migrated; Generator values, including 2=LOSSLESS,
 * are retained. */
#define NG_SETTINGS_VERSION 6
#define NG_SETTINGS_MARK_LINE NG_SETTINGS_MARK "6. A line behind # follows NG's default, also a later one. Keep this line.\\n" """,
)
replace_once(
    "loader/preset.h",
    """ * - before version 5 (also beta1's): each active line generator=2 is written as generator=0, the rest of the line as
 *   it was. Generator 2 was LSFG, which NG no longer has; it ran MOTION wherever its file was missing, so MOTION stays
 *   the player's choice (a preset does not take the row over). In a file of version 5 a 2 is out of range: refused, as
 *   any such value.""",
    """ * - in this LSFG4 build: generator=2 is in range and selects LOSSLESS (LSFG 4.0). It stays as written when a file
 *   from an earlier version is migrated; it is not changed to generator=0.""",
)
replace_once(
    "loader/preset.c",
    """ * report then, set back to 0; Write Report On or Off now): its line in an older file goes behind a # once. Version 4:
 * the same for web_qr, which the loader set back to 0 by itself before (Phone Settings (QR Code) stays as set now).
 * Version 5: generator 2 was LSFG, which NG no longer has (it ran MOTION wherever its file was missing): an active
 * line generator=2 in an older file is written as generator=0 once, so MOTION stays the player's choice.
 */""",
    """ * report then, set back to 0; Write Report On or Off now): its line in an older file goes behind a # once. Version 4:
 * the same for web_qr, which the loader set back to 0 by itself before (Phone Settings (QR Code) stays as set now).
 * Version 6 in this LSFG4 build keeps generator=2 as LOSSLESS (LSFG 4.0), including in older settings files.
 */""",
)
# Remove the obsolete v5 rule that rewrote generator=2 to generator=0.
p = Path("loader/preset.c")
src = p.read_text(encoding="utf-8")
begin = "/* where the value of the line s..e is (after its '=' and up to a comment"
end = "static const struct ng_switch_row *switch_row"
if src.count(begin) != 1 or src.count(end) != 1:
    raise SystemExit("loader/preset.c: cannot uniquely locate obsolete generator migration helper")
a, b = src.index(begin), src.index(end, src.index(begin))
src = src[:a] + src[b:]
p.write_text(src, encoding="utf-8")
p = Path("loader/preset.c")
src = p.read_text(encoding="utf-8")
gen_field = "    int gen;        /* SF_MOVED: the lines generator=2 written as generator=0 (not among " + chr(96) + "lines" + chr(96) + ") */"
if src.count(gen_field) != 1:
    raise SystemExit("loader/preset.c: expected one obsolete gen status field")
src = src.replace(gen_field + chr(10), "")
p.write_text(src, encoding="utf-8")
replace_once(
    "loader/preset.c",
    "sf.version = version, sf.from = version, sf.lines = 0, sf.qr = 0, sf.gen = 0, sf.news[0] = 0;",
    "sf.version = version, sf.from = version, sf.lines = 0, sf.qr = 0, sf.news[0] = 0;",
)
replace_once(
    "loader/preset.c",
    """        /* Generator before version 5: 2 was LSFG, which NG no longer has. Where its file was missing (every player's
         * console) 2 ran MOTION, exactly as 0. The line is written as generator=0 (the rest of it as it was), so MOTION
         * stays the player's own choice: a preset does not take the row over. Generator is a preset's row, so sw is
         * NULL here: the line is known by its name */
        unsigned v0 = 0, v1 = 0;
        const int gen = version < 5 && len == sizeof "generator" - 1 && !memcmp(at_name, "generator", len) &&
                        value_is(text + i, text + e, 2, &v0, &v1);
        if (hide)
            out[o++] = '#';
        sf.lines += hide;
        sf.qr += qr;
        sf.gen += gen;
        if (gen) {
            memcpy(out + o, text + i, v0);
            o += v0;
            out[o++] = '0';
            memcpy(out + o, text + i + v1, e - i - v1);
            o += e - i - v1;
        } else {
            memcpy(out + o, text + i, e - i);
            o += e - i;
        }""",
    """        if (hide)
            out[o++] = '#';
        sf.lines += hide;
        sf.qr += qr;
        memcpy(out + o, text + i, e - i);
        o += e - i;""",
)
replace_once("loader/preset.c", "return sf.lines + sf.gen;", "return sf.lines;")
replace_once(
    "loader/preset.c",
    """        if (n > 0 && (size_t)n < cap)
            n += snprintf(out + n, cap - (size_t)n, "%d line%s of generator=2 written as generator=0 (before version 5 "
                          "Generator 2 was LSFG, which NG no longer has), so Generator is MOTION\\\\n", sf.gen,
                          sf.gen == 1 ? "" : "s");""",
    """        if (n > 0 && (size_t)n < cap)
            n += snprintf(out + n, cap - (size_t)n, "Generator 2 is LOSSLESS in this build; Generator values stay as written\\\\n");""",
)
replace_once(
    "loader/preset.c",
    """            n = snprintf(out, cap, "settings_file=version %d, and it could NOT be brought to version %d: %s. Its lines "
                         "stay as written, so %s%sa line generator=2 is not read (the preset or the default decides the "
                         "Generator)\\\\n", sf.from, NG_SETTINGS_VERSION,
                         sf.state == SF_CUT ? "the file is 8 KiB or more" : "it could not be written",
                         sf.from < 3 ? "a line report=0 left by Write Report before version 3 keeps Write Report Off, " : "",
                         sf.from < 4 ? "a line web_qr=0 left by the loader before version 4 keeps Phone Settings Off, and "
                                     : "");""",
    """            n = snprintf(out, cap, "settings_file=version %d, and it could NOT be brought to version %d: %s. Its lines "
                         "stay as written, so %s%sGenerator 2 is LOSSLESS in this build; generator values remain readable\\\\n",
                         sf.from, NG_SETTINGS_VERSION,
                         sf.state == SF_CUT ? "the file is 8 KiB or more" : "it could not be written",
                         sf.from < 3 ? "a line report=0 left by Write Report before version 3 keeps Write Report Off, " : "",
                         sf.from < 4 ? "a line web_qr=0 left by the loader before version 4 keeps Phone Settings Off, and "
                                     : "");""",
)
# Update the migration tests: v6 is current, v7 is a later file, and generator=2 is preserved.
p = Path("tests/host/extras_test.c")
src = p.read_text(encoding="utf-8")
src = src.replace("version 5", "version 6")
src = src.replace("0 lines of generator=2 written as generator=0", "Generator 2 is LOSSLESS in this build; Generator values stay as written")
src = src.replace("a line generator=2 is not read", "Generator 2 is LOSSLESS in this build")
src = src.replace("# NG settings file version 6: newer", "# NG settings file version 7: newer")
if src.count("# NG settings file version 7: newer") != 2:
    raise SystemExit("tests/host/extras_test.c: future-version fixture was not updated twice")
start = "    /* a file of version 4: Generator 2 was LSFG, which NG no longer has;"
end = '    unlink(path("settings.txt"));'
if src.count(start) != 1:
    raise SystemExit("tests/host/extras_test.c: cannot locate version-4 migration test")
a = src.index(start)
b = src.index(end, a)
new_test = """    /* A v4 file's generator=2 was LSFG. This build reintroduces it as LOSSLESS, so it is now valid and must
     * survive migration unchanged (including whitespace, a sign and a trailing comment). The malformed last value
     * remains skipped and does not overwrite the valid LOSSLESS choice. */
    static const char v4[] = "# NG settings file version 4. A line behind # follows NG's default, also a later one. Keep this line.\\\\n";
    snprintf(text, sizeof text, "%s#generator=2\\\\ngenerator=2\\\\n  generator = +2  # mine\\\\nweb_qr=0\\\\ngenerator=1x\\\\n", v4);
    put_file("settings.txt", text);
    EXPECT(ng_settings_load(path("settings.txt"), &cfg, NG_MODEL_PRO) == 1 && cfg.generator == 2 && cfg.web_qr == 0);
    EXPECT(ng_settings_migrate(path("settings.txt")) == 0);
    EXPECT(file_text("settings.txt", out, sizeof out) > 0 &&
           !strcmp(out, NG_SETTINGS_MARK_LINE "#generator=2\\\\ngenerator=2\\\\n  generator = +2  # mine\\\\nweb_qr=0\\\\n"
                        "generator=1x\\\\n"));
    EXPECT(ng_settings_load(path("settings.txt"), &cfg, NG_MODEL_PRO) == 1 && cfg.generator == 2 && cfg.web_qr == 0);
    EXPECT(ng_settings_file_status(line, sizeof line) > 0 &&
           strstr(line, "settings_file=version 6 since this loader's start, from version 4:") &&
           strstr(line, "Generator 2 is LOSSLESS in this build") && !strstr(line, "web_qr") && !strstr(line, "of report"));
    /* FSR3 remains independently selectable after migration. */
    EXPECT(ng_settings_set(path("settings.txt"), "generator", 1) == 0);
    const long gen_len = file_text("settings.txt", text, sizeof text);
    EXPECT(ng_settings_migrate(path("settings.txt")) == 0 && file_text("settings.txt", out, sizeof out) == gen_len &&
           !strcmp(out, text));
    EXPECT(ng_settings_load(path("settings.txt"), &cfg, NG_MODEL_PRO) >= 0 && cfg.generator == 1);
    /* A large old file cannot be rewritten, but its generator=2 is still read as LOSSLESS. */
    {
        static char big[9000];
        int k = snprintf(big, sizeof big, "%sgenerator=2\\\\n", v4);
        while (k < 8300)
            k += snprintf(big + k, sizeof big - (size_t)k, "# a long comment line of the player's own, to make the file big\\\\n");
        put_file("settings.txt", big);
        EXPECT(ng_settings_migrate(path("settings.txt")) == -1 && file_text("settings.txt", out, sizeof out) == k);
        EXPECT(ng_settings_file_status(line, sizeof line) > 0 &&
               strstr(line, "settings_file=version 4, and it could NOT be brought to version 6") &&
               strstr(line, "Generator 2 is LOSSLESS in this build") && !strstr(line, "web_qr") && !strstr(line, "Write Report"));
        EXPECT(ng_settings_load(path("settings.txt"), &cfg, NG_MODEL_PRO) == 0 && cfg.generator == 2);
    }
    /* A damaged file with many old version lines still follows the bounded rewrite rules. */
    for (int lines = 125; lines <= 280; lines += lines == 125 ? 1 : 154) {
        static char many[8192];
        int k = 0;
        for (int i = 0; i < lines; i++)
            k += snprintf(many + k, sizeof many - (size_t)k, "# NG settings file version 4\\\\n");
        put_file("settings.txt", many);
        const int rc = ng_settings_migrate(path("settings.txt"));
        const long now = file_text("settings.txt", out, sizeof out);
        EXPECT(ng_settings_file_status(line, sizeof line) > 0);
        if (lines == 125)
            EXPECT(rc == 0 && now == 125 * (long)(sizeof NG_SETTINGS_MARK_LINE - 1) && !strncmp(out, NG_SETTINGS_MARK_LINE,
                   sizeof NG_SETTINGS_MARK_LINE - 1) && strstr(line, "settings_file=version 6 since this loader's start"));
        else
            EXPECT(rc == -1 && now == k && !strcmp(out, many) &&
                   strstr(line, "settings_file=version 4, and it could NOT be brought to version 6"));
    }
"""
src = src[:a] + new_test + src[b:]
p.write_text(src, encoding="utf-8")
tick = chr(96)
replace_once(
    "docs/SWITCHES.md",
    "In a file of\nversion 4 or before, " + tick + "generator=2" + tick + " was LSFG, which NG no longer has: the loader writes the line as\n" +
    tick + "generator=0" + tick + " once, so Generator is MOTION (status.txt " + tick + "settings_file=" + tick + ").",
    "In this LSFG4 build, generator=2 selects LOSSLESS (LSFG 4.0). Files from earlier versions retain that value\n" +
    "when their version line is migrated; the loader does not silently change the player's Generator choice (settings_file).",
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
