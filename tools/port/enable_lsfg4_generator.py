#!/usr/bin/env python3
"""Give LSFG4 its own Generator value without changing MOTION or FSR3.

Run after the LSFG4 + GTA VI multi-version source merge. The web settings page and
the in-game menu are both generated from switches/switches.def.
"""
from pathlib import Path
import re
import subprocess
import sys

def replace_once(path, old, new):
    p = Path(path)
    s = p.read_text(encoding="utf-8")
    count = s.count(old)
    if count != 1:
        raise SystemExit(f"{path}: expected exactly one target, found {count}: {old!r}")
    p.write_text(s.replace(old, new), encoding="utf-8")

# Port the PR #281 version-folder build graph into the newer LSFG4 Makefile.
# Keep LSFG4-only targets (send/TLS and its additional host tests) intact.
replace_once(
    "Makefile",
    """PATCH_C    := loader/patch.c loader/xml.c games/patch_sets.c games/gta6/patches.c games/gta6/patches_gen.c \\
              games/gta6/patches_vipatch.c games/gta6/patches_1003.c games/gta6/patches_vipatch_1003.c
GAMETAB_C  := loader/gametab.c loader/reset.c games/gametabs.c games/gta6/gametab_gen.c \\
              games/gta6/1003/gametab_gen.c""",
    """PATCH_C    := loader/patch.c loader/xml.c games/patch_sets.c games/gta6/01.002.001/patches.c games/gta6/01.002.001/patches_gen.c \\
              games/gta6/01.002.001/patches_vipatch.c games/gta6/01.003.001/patches.c games/gta6/01.003.001/patches_gen.c
GAMETAB_C  := loader/gametab.c loader/reset.c games/gametabs.c games/gta6/01.002.001/gametab_gen.c games/gta6/01.003.001/gametab_gen.c
GAME_C     := games/gta6/01.002.001/game.c games/gta6/01.003.001/game.c""",
)
replace_once(
    "Makefile",
    "LOADER_C   := loader/main.c loader/inject.c $(LIFE_C) loader/place.c loader/sensors.c loader/uiscan.c loader/text.c games/games.c games/gta6/game.c $(COMMON_C) $(PATCH_C) \\",
    "LOADER_C   := loader/main.c loader/inject.c $(LIFE_C) loader/place.c loader/sensors.c loader/uiscan.c loader/text.c games/games.c $(GAME_C) $(COMMON_C) $(PATCH_C) \\",
)
replace_once(
    "Makefile",
    """$(BUILD)/host/pause_image_test.ok: tests/host/pause_image_test.py $(PAUSE_BINS) games/gta6/gametab.py tools/gen_pause_image.py \\
                                   tools/gen_sunset.py tools/gen_font.py""",
    """$(BUILD)/host/pause_image_test.ok: tests/host/pause_image_test.py $(PAUSE_BINS) games/gta6/01.002.001/gametab.py tools/gen_pause_image.py \\
                                   tools/gen_sunset.py tools/gen_font.py""",
)
replace_once(
    "Makefile",
    "$(PY) tests/host/pause_image_test.py $(PAUSE_BINS) games/gta6",
    "$(PY) tests/host/pause_image_test.py $(PAUSE_BINS) games/gta6/01.002.001",
)
replace_once(
    "Makefile",
    "$(BUILD)/host/budget_test.ok: tests/host/budget_test.c loader/budget.c loader/budget.h games/gta6/game.c common/ng_game.h",
    "$(BUILD)/host/budget_test.ok: tests/host/budget_test.c loader/budget.c loader/budget.h games/gta6/01.002.001/game.c common/ng_game.h",
)
replace_once(
    "Makefile",
    "$(HOSTCC) -O1 -g $(WARN) -o $(@:.ok=) tests/host/budget_test.c loader/budget.c games/gta6/game.c",
    "$(HOSTCC) -O1 -g $(WARN) -o $(@:.ok=) tests/host/budget_test.c loader/budget.c games/gta6/01.002.001/game.c",
)
replace_once(
    "Makefile",
    "$(BUILD)/host/place_test.ok: tests/host/place_test.c loader/place.c loader/place.h games/gta6/game.c common/ng_game.h",
    "$(BUILD)/host/place_test.ok: tests/host/place_test.c loader/place.c loader/place.h games/gta6/01.002.001/game.c common/ng_game.h",
)
replace_once(
    "Makefile",
    "$(HOSTCC) -O1 -g $(WARN) -o $(@:.ok=) tests/host/place_test.c loader/place.c games/gta6/game.c",
    "$(HOSTCC) -O1 -g $(WARN) -o $(@:.ok=) tests/host/place_test.c loader/place.c games/gta6/01.002.001/game.c",
)
replace_once(
    "Makefile",
    """$(BUILD)/$(1)/host/patch_test.ok: tests/host/patch_test.c $(PATCH_C) loader/place.c games/gta6/game.c $(SWITCH_SRC) \\
                                  $(wildcard loader/*.h common/*.h games/gta6/*.h)""",
    """$(BUILD)/$(1)/host/patch_test.ok: tests/host/patch_test.c $(PATCH_C) loader/place.c $(GAME_C) $(SWITCH_SRC) \\
                                  $(wildcard loader/*.h common/*.h games/gta6/*/*.h)""",
)
replace_once(
    "Makefile",
    "    loader/place.c games/gta6/game.c $(COMMON_C)",
    "    loader/place.c $(GAME_C) $(COMMON_C)",
)
replace_once(
    "Makefile",
    """$(BUILD)/$(1)/host/gametab_test.ok: tests/host/gametab_test.c $(GAMETAB_C) loader/preset.c $(PATCH_C) loader/place.c games/gta6/game.c $(SWITCH_SRC) \\
                                    $(wildcard loader/*.h common/*.h) $(PAUSE_IMAGE_C)""",
    """$(BUILD)/$(1)/host/gametab_test.ok: tests/host/gametab_test.c $(GAMETAB_C) loader/preset.c $(PATCH_C) loader/place.c $(GAME_C) $(SWITCH_SRC) \\
                                    $(wildcard loader/*.h common/*.h) $(PAUSE_IMAGE_C)""",
)
replace_once(
    "Makefile",
    "    games/gta6/game.c $(COMMON_C) $(PAUSE_IMAGE_C)",
    "    $(GAME_C) $(COMMON_C) $(PAUSE_IMAGE_C)",
)
# Add the multi-title/multi-version host test to the mandatory test gate.
replace_once(
    "Makefile",
    "      $(BUILD)/host/post_test.ok $(BUILD)/host/send_test.ok $(BUILD)/host/rest_test.ok",
    "      $(BUILD)/host/post_test.ok $(BUILD)/host/send_test.ok $(BUILD)/host/rest_test.ok $(BUILD)/host/versions_test.ok",
)
replace_once(
    "Makefile",
    """# FGNG's rows in the game's Settings menu: the loader side against a stand-in game
define GAMETAB_TEST""",
    """# One game at several versions and under several title IDs: real profiles and patch tables.
$(BUILD)/host/versions_test.ok: tests/host/versions_test.c $(PATCH_C) loader/place.c games/games.c $(GAME_C) $(SWITCH_SRC) \\
                                $(wildcard loader/*.h common/*.h games/gta6/*/*.h)
	@mkdir -p $(@D)
	$(HOSTCC) -O1 -g $(WARN) -o $(@:.ok=) tests/host/versions_test.c $(PATCH_C) loader/place.c games/games.c $(GAME_C) $(COMMON_C)
	$(@:.ok=) $(@D)/versions_test.d
	@touch $@

# FGNG's rows in the game's Settings menu: the loader side against a stand-in game
define GAMETAB_TEST""",
)
replace_once(
    "Makefile",
    """# graphics-titles.json> checks games/gta6/graphics_titles.py against it)
$(BUILD)/host/gametab_gen_test.ok: tests/host/gametab_gen_test.py tools/gen_gametab.py games/gta6/gametab_gen.c \\
                                   games/gta6/gametab.py games/gta6/gametab_vipatch.py games/gta6/gametab_caves.S \\
                                   games/gta6/graphics_titles.py docs/GRAPHICS_TITLES.md \\
                                   games/gta6/patches_gen.c games/gta6/patches_vipatch.c switches/switches.def
	@mkdir -p $(@D)
	$(PY) tests/host/gametab_gen_test.py switches/switches.def games/gta6 games/gta6/gametab_gen.c
	@touch $@

# games/gta6/gametab_gen.c again (needs clang, ld.lld, llvm-objcopy, llvm-nm); the file is kept in this tree
gen-gametab:
	$(PY) tools/gen_gametab.py switches/switches.def games/gta6 games/gta6/gametab_gen.c""",
    """# graphics-titles.json> checks games/gta6/01.002.001/graphics_titles.py against it)
$(BUILD)/host/gametab_gen_test.ok: tests/host/gametab_gen_test.py tools/gen_gametab.py games/gta6/01.002.001/gametab_gen.c \\
                                   games/gta6/01.002.001/gametab.py games/gta6/01.002.001/gametab_vipatch.py games/gta6/01.002.001/gametab_caves.S \\
                                   games/gta6/01.002.001/graphics_titles.py docs/GRAPHICS_TITLES.md \\
                                   games/gta6/01.002.001/patches_gen.c games/gta6/01.002.001/patches_vipatch.c switches/switches.def
	@mkdir -p $(@D)
	$(PY) tests/host/gametab_gen_test.py switches/switches.def games/gta6/01.002.001 games/gta6/01.002.001/gametab_gen.c
	@touch $@

# Each GTA VI version's gametab_gen.c is regenerated independently.
gen-gametab:
	$(PY) tools/gen_gametab.py switches/switches.def games/gta6/01.002.001 games/gta6/01.002.001/gametab_gen.c
	$(PY) tools/gen_gametab.py switches/switches.def games/gta6/01.003.001 games/gta6/01.003.001/gametab_gen.c""",
)
replace_once(
    "Makefile",
    """$(BUILD)/$(1)/host/life_test.ok: tests/host/life_test.c $(LIFE_C) loader/life.h loader/inject.h games/gta6/game.c \\
                                 loader/preset.c loader/preset.h $(wildcard common/*.h) $(SWITCH_SRC)""",
    """$(BUILD)/$(1)/host/life_test.ok: tests/host/life_test.c $(LIFE_C) loader/life.h loader/inject.h games/gta6/01.002.001/game.c \\
                                 loader/preset.c loader/preset.h $(wildcard common/*.h) $(SWITCH_SRC)""",
)
replace_once(
    "Makefile",
    "tests/host/life_test.c $(LIFE_C) loader/preset.c games/gta6/game.c \\",
    "tests/host/life_test.c $(LIFE_C) loader/preset.c games/gta6/01.002.001/game.c \\",
)
replace_once(
    "Makefile",
    "games/gta6/patches_gen.c tools/patch_sites.txt $(if $(wildcard games/gta6/patch_stock.txt),--stock games/gta6/patch_stock.txt)",
    "games/gta6/01.002.001/patches_gen.c tools/patch_sites.txt $(if $(wildcard games/gta6/01.002.001/patch_stock.txt),--stock games/gta6/01.002.001/patch_stock.txt)",
)
replace_once(
    "Makefile",
    "tools/gen_vipatch.py $(VIPATCH_SRC) games/gta6/patches_gen.c $(DUMP_DIR) games/gta6/patches_vipatch.c",
    "tools/gen_vipatch.py $(VIPATCH_SRC) games/gta6/01.002.001/patches_gen.c $(DUMP_DIR) games/gta6/01.002.001/patches_vipatch.c",
)
replace_once(
    "Makefile",
    "$(BUILD)/$(1)/core/applystub.bin games/gta6/game.c $(wildcard common/*.h) $(SWITCH_SRC)",
    "$(BUILD)/$(1)/core/applystub.bin games/gta6/01.002.001/game.c $(wildcard common/*.h) $(SWITCH_SRC)",
)
replace_once(
    "Makefile",
    "tests/host/live_test.c loader/live.c loader/reset.c loader/preset.c games/gta6/game.c \\",
    "tests/host/live_test.c loader/live.c loader/reset.c loader/preset.c games/gta6/01.002.001/game.c \\",
)
replace_once(
    "Makefile",
    "gpu/ng_gpu_words.c games/games.c games/gta6/game.c $(wildcard loader/*.h common/*.h gpu/*.h games/*.h)",
    "gpu/ng_gpu_words.c games/games.c $(GAME_C) $(wildcard loader/*.h common/*.h gpu/*.h games/*.h)",
)
replace_once(
    "Makefile",
    "tests/host/inject_test.c gpu/ng_gpu_words.c loader/uiscan.c games/games.c games/gta6/game.c",
    "tests/host/inject_test.c gpu/ng_gpu_words.c loader/uiscan.c games/games.c $(GAME_C)",
)


# Resolve the overlapping GTA VI multi-title change against the newer LSFG4 main base.
# The upstream LSFG4 line added title_more[3]; GTA VI 01.003.001 needs one profile to serve
# PPSA01547 and PPSA38500. Use the PR #281 title_ids array and keep the newer build_of logic.
replace_once(
    "common/ng_game.h",
    """    const char *title_id;  /* how the system names the game, for example "PPSA38500" */
    const char *title_more[3]; /* further title IDs the same program is sold under (another region, another edition):
                                * the profile's addresses are tried for them too, each checked before a write. NULL ends */""",
    """    /* Every title ID whose program at this profile's version is the same executable. NULL ends the list. */
    const char *title_ids[NG_GAME_TITLES];""",
)
replace_once(
    "loader/inject.c",
    "static char other_logged[16], build_logged[16]; /* the last title ID and game version named in the black box */",
    "static char other_logged[16], build_logged[16], found_title[16]; /* the last title ID and game version named in the black box */",
)
replace_once(
    "loader/inject.c",
    """        if (!closing && strstr(ki->ki_comm, "eboot") && sceKernelGetAppInfo(ki->ki_pid, &info) == 0)
            for (unsigned g = 0; g < ng_game_count; g++) {
                const int more = sizeof ng_games[g]->title_more / sizeof ng_games[g]->title_more[0];
                for (int k = -1; k < more; k++) { /* title_id, then title_more */
                    const char *title = k < 0 ? ng_games[g]->title_id : ng_games[g]->title_more[k];
                    if (!title)
                        break;
                    /* the title is looked for anywhere in the record: its layout differs between firmwares */
                    const size_t n = strlen(title);
                    for (size_t o = 0; o + n <= sizeof info; o++)
                        if (!memcmp((const char *)&info + o, title, n)) {
                            found = ki->ki_pid;
                            *game = ng_games[g];
                            if (k >= 0 && strcmp(other_logged, title)) {
                                snprintf(other_logged, sizeof other_logged, "%s", title);
                                ng_bb("the game runs under title ID %s (pid %d): %s's addresses, each checked before a write",
                                      title, (int)ki->ki_pid, ng_games[g]->title_id);
                            }
                        }
                }
            }""",
    """        if (!closing && strstr(ki->ki_comm, "eboot") && sceKernelGetAppInfo(ki->ki_pid, &info) == 0)
            for (unsigned g = 0; g < ng_game_count; g++)
                for (unsigned k = 0; k < NG_GAME_TITLES && ng_games[g]->title_ids[k]; k++) {
                    const char *title = ng_games[g]->title_ids[k];
                    /* the title is looked for anywhere in the record: its layout differs between firmwares */
                    const size_t n = strlen(title);
                    for (size_t o = 0; o + n <= sizeof info; o++)
                        if (!memcmp((const char *)&info + o, title, n)) {
                            found = ki->ki_pid;
                            *game = ng_games[g];
                            snprintf(found_title, sizeof found_title, "%s", title);
                            if (k > 0 && strcmp(other_logged, title)) {
                                snprintf(other_logged, sizeof other_logged, "%s", title);
                                ng_bb("the game runs under title ID %s (pid %d): %s's addresses, each checked before a write",
                                      title, (int)ki->ki_pid, ng_games[g]->title_ids[0]);
                            }
                        }
                }""",
)
replace_once(
    "loader/inject.c",
    'if (strcmp(v->title_id, game->title_id) || !v->register_stub || rd(pid, base + v->register_stub, jump, 6) != 0)',
    'if (!ng_game_has_title(v, found_title) || !v->register_stub || rd(pid, base + v->register_stub, jump, 6) != 0)',
)

replace_once(
    "switches/switches.def",
    'NG_SWITCH(generator,   USER,  0, 0,   1, 0, "Generator: 0 = MOTION, 1 = FSR3")',
    'NG_SWITCH(generator,   USER,  0, 0,   2, 0, "MOTION is the original FGNG method; FSR3 uses AMD optical flow; LOSSLESS uses Lossless Scaling Frame Generation 4.0. Generate lsfg4.ngp from your own Lossless Scaling 4.0 installation and copy it to /data/ps5-fg-ng/. If missing or unusable, LOSSLESS falls back to MOTION.")',
)
replace_once(
    "switches/switches.def",
    """NG_MENU(generator, "Generator", "How the added frames are made. FSR3 uses the least GPU time.", "0:MOTION|1:FSR3", LIVE)""",
    """NG_MENU(generator, "Generator", "LSFG4 requires lsfg4.ngp from Lossless Scaling 4.0 in /data/ps5-fg-ng/.", "MOTION|FSR3|LOSSLESS", LIVE)""",
)
replace_once(
    "switches/switches.def",
    """NG_MENU(hud, "HUD Rules", "How MOTION and FSR3 keep the HUD clean when they cannot read the game's UI layer, as with UI Masks Off.", "By the game's UI mark|Always|None", LIVE)""",
    """NG_MENU(hud, "HUD Rules", "HUD handling when MOTION/FSR3 cannot read the game's UI layer.", "By the game's UI mark|Always|None", LIVE)""",
)
replace_once(
    "switches/switches.def",
    """NG_MENU(game_fps, "Game FPS Counter", "The game's own FPS, CPU and GPU counter.", "", START)
NG_SECTION(start, "Game Start")
NG_MENU(skip_intro, "Skip Intro", "Skips the logo movie when the game starts.", "", START)""",
    """NG_SECTION(start, "Game Start")
NG_MENU(skip_intro, "Skip Intro", "Skips the logo movie when the game starts.", "", START)
NG_MENU(game_fps, "Game FPS Counter", "The game's own FPS, CPU and GPU counter.", "", START)""",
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
# Give Generator the probed three-option list previously used by HUD. HUD
# remains a named numeric row; all other in-game Stepper mappings stay unchanged.
for version in ("01.002.001", "01.003.001"):
    p = Path("games/gta6") / version / "gametab.py"
    src = p.read_text(encoding="utf-8")
    # Move one trailing base row into the reserved menu block to free the small
    # game-image text allocation needed by the third option name.
    if src.count("BASE_ROWS = 18") != 1:
        raise SystemExit(f"{p}: expected the known 18-row base layout")
    src = src.replace("BASE_ROWS = 18", "BASE_ROWS = 17")
    old = '"generator": 0x2DB6307E, "mode":'
    new = '"generator": 0x12CE3FA6, "mode":'
    if src.count(old) != 1:
        raise SystemExit(f"{p}: cannot locate Generator borrowed-list mapping")
    src = src.replace(old, new)
    old = '"hud": 0x12CE3FA6'
    if src.count(old) != 1:
        raise SystemExit(f"{p}: cannot locate HUD borrowed-list mapping")
    src = src.replace(old + ", ", "")
    p.write_text(src, encoding="utf-8")

replace_once(
    "tests/host/gametab_test.c",
    "# NG settings file version 5. A line behind # follows ",
    "# NG settings file version 6. A line behind # follows ",
)

# With explicit mode selection, MOTION does not probe or report the LSFG4 pack.
# The no-file baseline therefore has an untouched (zero) pack report, not the
# old automatic-pack NG_PACK_UNFIT/NG_PACK_NO_FILE status.
replace_once(
    "tests/host/pack_test.h",
    """    EXPECT(base.rep.state == NG_PACK_UNFIT && base.rep.why == NG_PACK_NO_FILE && base.rep.there == 0 && base.rep.starts == 0 &&
           base.rep.retries == 0);""",
    """    EXPECT(base.rep.state == 0 && base.rep.why == 0 && base.rep.there == 0 && base.rep.starts == 0 &&
           base.rep.retries == 0);""",
)

# Pack host tests used generator=0 for the old automatic pack path. With the explicit
# selector, pack execution is LOSSLESS=2; keep the two baseline no-file MOTION cases at 0.
p = Path("tests/host/pack_test.h")
src = p.read_text(encoding="utf-8")
start = src.index("    /* c. the pack, 30 to 60:")
end = src.index("\n}", start)
section = src[start:end]
count = section.count(".generator = 0")
if count != 22:
    raise SystemExit(f"tests/host/pack_test.h: expected 22 pack-mode fixtures, found {count}")
section = section.replace(".generator = 0", ".generator = 2")
src = src[:start] + section + src[end:]
old = "            t->s->cfg.generator = !t->s->cfg.generator, t->s->cfg_set = 1;"
new = "            t->s->cfg.generator = t->s->cfg.generator == 1 ? 2 : 1, t->s->cfg_set = 1;"
if src.count(old) != 1:
    raise SystemExit("tests/host/pack_test.h: generator switch transition not unique")
src = src.replace(old, new)
old = "        const int setting = t->s->cfg.generator != 0;"
new = "        const int setting = t->s->cfg.generator == 1;"
if src.count(old) != 1:
    raise SystemExit("tests/host/pack_test.h: setting classification not unique")
src = src.replace(old, new)
p.write_text(src, encoding="utf-8")


# The three-option Generator takes the verified HUD list; HUD itself stays a
# numeric row. Keep the host models aligned with that one-for-one reassignment.
replace_once(
    "tests/host/gametab_gen_test.py",
    '    "generator": (0x2DB6307E, ["MOTION", "FSR3"]),',
    '    "generator": (0x12CE3FA6, ["MOTION", "FSR3", "LOSSLESS"]),',
)
replace_once(
    "tests/host/gametab_gen_test.py",
    'NUMBER_ROWS = {"sharpen": (0, 100), "counter_box": (0, 100), "queue": (1, 4), "live_render": (0, 2)}',
    'NUMBER_ROWS = {"hud": (0, 2), "sharpen": (0, 100), "counter_box": (0, 100), "queue": (1, 4), "live_render": (0, 2)}',
)
replace_once(
    "tests/host/gametab_gen_test.py",
    '"the 48 rows: 18 Steppers with names, 4 numbers, the rest toggles"',
    '"the 48 rows: 17 Steppers with names, 5 numbers, the rest toggles"',
)
replace_once(
    "tests/host/gametab_gen_test.py",
    'len(set(r["list"] for r in plain if r["list"])) == 18 and len(set(used)) == len(used) == 67',
    'len(set(r["list"] for r in plain if r["list"])) == 17 and len(set(used)) == len(used) == 64',
)
replace_once(
    "tests/host/gametab_gen_test.py",
    '"one list per row, every option key once (67 options)"',
    '"one list per row, every option key once (64 options)"',
)
replace_once(
    "tests/host/gametab_gen_test.py",
    '    "hud": (0x12CE3FA6, ["By the game\'s UI mark", "Always", "None"]),',
    "",
)
replace_once(
    "tests/host/gametab_gen_test.py",
    '"BORROW_ROWS: the eighteen named rows"',
    '"BORROW_ROWS: the seventeen named rows"',
)
replace_once(
    "tests/host/gametab_gen_test.py",
    'consts["list_texts"] == 67',
    'consts["list_texts"] == 64',
)
replace_once(
    "tests/host/gametab_gen_test.py",
    'len(m["table"]) - 67',
    'len(m["table"]) - 64',
)
replace_once(
    "tests/host/gametab_gen_test.py",
    '"build: the 67 option texts counted"',
    '"build: the 64 option texts counted"',
)
replace_once(
    "tests/host/gametab_test.c",
    '    { "generator", 0x2db6307e, 2, 0, { 0x57d214fa, 0x85ed33f1 }, { "MOTION", "FSR3" } },\n',
    '    { "generator", 0x12ce3fa6, 3, 0, { 0x5b9b9e2d, 0xfd9b955d, 0x4522f370 }, { "MOTION", "FSR3", "LOSSLESS" } },\n',
)
replace_once(    "tests/host/gametab_test.c",
    '    { "hud", 0x12ce3fa6, 3, 0, { 0x5b9b9e2d, 0xfd9b955d, 0x4522f370 }, { "By the game\'s UI mark", "Always", "None" } },\n',
    "",
)

replace_once(
    "tests/host/gametab_gen_test.py",
    'nb == game["BASE_ROWS"] == 18 and len(rows) > nb',
    'nb == game["BASE_ROWS"] == 17 and len(rows) > nb',
)
replace_once(
    "tests/host/gametab_gen_test.py",
    '"the first 18 rows in the image, more in the block"',
    '"the first 17 rows in the image, more in the block"',
)
replace_once(
    "tests/host/gametab_test.c",
    "listed == STEPPERS && STEPPERS == 18 && added == 10 && in_block == 6 && options == 67",
    "listed == STEPPERS && STEPPERS == 17 && added == 10 && in_block == 6 && options == 64",
)
replace_once(
    "tests/host/gametab_test.c",
    "T->rows_base == 18 && T->rows > T->rows_base",
    "T->rows_base == 17 && T->rows > T->rows_base",
)
replace_once(
    "tests/host/gametab_test.c",
    '"generator 0x2db6307e, "',
    '"generator 0x12ce3fa6, "',
)

replace_once(
    "tests/host/gametab_test.c",
    '''        EXPECT(row("render")->values && row("render")->values[0] == 0 && row("generator")->values &&
               row("generator")->values[0] == 0);''',
    '''        EXPECT(row("render")->values && row("render")->values[0] == 0 &&
               row("generator")->list == 0x12ce3fa6 && !row("generator")->values);''',
)
replace_once(
    "tests/host/gametab_test.c",
    "text_object(0x57d214fa)",
    "text_object(0x5b9b9e2d)",
)

# Moving Game FPS Counter into Game Start puts three rows in the menu block before Game TAA.
replace_once(
    "tests/host/gametab_test.c",
    "T->row[T->rows_base + 2 + i]",
    "T->row[T->rows_base + 3 + i]",
)
test_path = Path("tests/host/gametab_test.c")
test_src = test_path.read_text(encoding="utf-8")
old = "0 of its 30 rows on"
if test_src.count(old) != 2:
    raise SystemExit(f"tests/host/gametab_test.c: expected two menu-block row-count checks, found {test_src.count(old)}")
test_path.write_text(test_src.replace(old, "0 of its 35 rows on"), encoding="utf-8")
replace_once(
    "tests/host/gametab_test.c",
    "game_menu=added: 18 rows in its own tab",
    "game_menu=added: 17 rows in its own tab",
)
replace_once(
    "tests/host/gametab_test.c",
    "FGNG Settings shows its first 18 rows",
    "FGNG Settings shows its first 17 rows",
)
replace_once(
    "tests/host/gametab_test.c",
    "game_menu_lists=18 rows show the game's Stepper with FGNG's names:",
    "game_menu_lists=17 rows show the game's Stepper with FGNG's names:",
)
replace_once(
    "tests/host/gametab_test.c",
    "game_menu_lists=12 rows show the game's Stepper with FGNG's names:",
    "game_menu_lists=11 rows show the game's Stepper with FGNG's names:",
)
# The Credits rows are immutable information rows (offset 0xffff), not ng_cfg fields.
# Keep the host tests from dereferencing that sentinel or requiring a switch for those rows.
replace_once(
    "tests/host/gametab_test.c",
    """        const struct ng_gametab_row *r = &T->row[i];
        const int32_t v = *(const int32_t *)((const char *)&d + r->offset);""",
    """        const struct ng_gametab_row *r = &T->row[i];
        if (r->offset == 0xffffu) {
            if (strncmp(r->name, "credit_", 7) || r->min != 0 || r->max != 0 || r->bytes != 4 ||
                r->restart || r->list || r->values || !r->keep || (r->dflt && dflt_of(r->name) != 0.0))
                return 0;
            continue;
        }
        const int32_t v = *(const int32_t *)((const char *)&d + r->offset);""",
)
replace_once(
    "tests/host/gametab_test.c",
    """    unsigned wrong = 0;
    for (unsigned i = 0; i < T->rows; i++) {
        const struct ng_switch_row *s = switch_row(T->row[i].name);
        wrong += !s || s->offset != T->row[i].offset;
    }
    EXPECT(wrong == 0);""",
    """    unsigned wrong = 0, information = 0;
    for (unsigned i = 0; i < T->rows; i++) {
        const struct ng_gametab_row *r = &T->row[i];
        if (r->offset == 0xffffu) {
            information++;
            wrong += strncmp(r->name, "credit_", 7) != 0 || r->min != 0 || r->max != 0 || r->bytes != 4 ||
                     r->restart || r->list || r->values || !r->keep;
            continue;
        }
        const struct ng_switch_row *s = switch_row(r->name);
        wrong += !s || s->offset != r->offset;
    }
    EXPECT(wrong == 0 && information == 4);""",
)
# Informational Credits rows are not settings and must not participate in Restore Default/All.
replace_once(
    "tools/gen_gametab.py",
    '        r["keep"] = r["name"] in keeps',
    '        r["keep"] = r["name"] in keeps or bool(r.get("info"))',
)
replace_once(
    "tests/host/gametab_gen_test.py",
    """    expect({row["name"] for row in rows if row["keep"]} == set(game["RESTORE_KEEPS"]),
           "the rows the game never resets (struct ng_gametab_row keep): RESTORE_KEEPS, the Preset among them")""",
    """    informational = {row["name"] for row in want_rows if row.get("info")}
    never_reset = set(game["RESTORE_KEEPS"]) | informational
    expect({row["name"] for row in rows if row["keep"]} == never_reset,
           "the rows the game never resets, including informational Credits rows")""",
)
replace_once(
    "tests/host/gametab_gen_test.py",
    'expect(r["no_reset"] == (row["name"] in game["RESTORE_KEEPS"]) == bool(row["keep"]) and r["default"] == w["row_default"] and',
    'expect(r["no_reset"] == (row["name"] in never_reset) == bool(row["keep"]) and r["default"] == w["row_default"] and',
)
replace_once(
    "tests/host/gametab_test.c",
    '    EXPECT(keeps == 6 && row("preset")->keep && row("auto_launch")->keep && row("web")->keep && row("web_qr")->keep &&',
    '    EXPECT(keeps == 10 && row("preset")->keep && row("auto_launch")->keep && row("web")->keep && row("web_qr")->keep &&',
)
# The generator test's independent order parser must count NG_INFO rows like NG_MENU rows.
replace_once(
    "tests/host/gametab_gen_test.py",
    """        m = re.match(r"NG_MENU\\(\\s*(\\w+)", ln)
        if m:
            lines.append((m.group(1), section))""",
    """        m = re.match(r"NG_MENU\\(\\s*(\\w+)", ln)
        if m:
            lines.append((m.group(1), section))
        m = re.match(r"NG_INFO\\(\\s*(\\w+)", ln)
        if m:
            lines.append((m.group(1), section))""",
)
# The LSFG4 upstream used generator=2 for an older pack and migrated it to MOTION.
# This integration deliberately reclaims 2 as LOSSLESS, so the settings-file schema
# must move to v6 and preserve generator=2 rather than rewriting the player's choice.
p = Path("loader/preset.h")
src = p.read_text(encoding="utf-8")
header_changes = [
    ("before may have generator=2, LSFG, which NG no longer has (ng_settings_migrate)",
     "before may have generator=2, retained as LOSSLESS (LSFG 4.0) in this build"),
    ("a version after 5:", "a version after 6:"),
    (" * generator before 5)", " * Generator 2 is retained as LOSSLESS)"),
    ("#define NG_SETTINGS_VERSION 5", "#define NG_SETTINGS_VERSION 6"),
    ('#define NG_SETTINGS_MARK_LINE NG_SETTINGS_MARK "5.', '#define NG_SETTINGS_MARK_LINE NG_SETTINGS_MARK "6.'),
]
for old, new in header_changes:
    count = src.count(old)
    if count != 1:
        raise SystemExit(f"loader/preset.h: expected one header marker, found {count}: {old!r}")
    src = src.replace(old, new)
# The detailed migration contract also needs to stop describing the removed rewrite.
start = " * - before version 5 (also beta1's):"
end = " * The file is written again once"
if src.count(start) != 1 or src.count(end) != 1:
    raise SystemExit("loader/preset.h: cannot locate detailed migration contract")
a, b = src.index(start), src.index(end, src.index(start))
replacement_text = (
    " * - in this LSFG4 build, generator=2 is in range and selects LOSSLESS (LSFG 4.0). It stays as written when a file\n"
    " *   from an earlier version is migrated; it is not changed to generator=0.\n"
)
src = src[:a] + replacement_text + src[b:]
p.write_text(src, encoding="utf-8")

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
p = Path("loader/preset.c")
src = p.read_text(encoding="utf-8")
begin = "        /* Generator before version 5:"
end = "    if (write_whole(path, out, o) != 0) {"
if src.count(begin) != 1 or src.count(end) != 1:
    raise SystemExit("loader/preset.c: cannot uniquely locate legacy generator rewrite")
i, j = src.index(begin), src.index(end, src.index(begin))
common = "\n".join([
    "        if (hide)",
    "            out[o++] = '#';",
    "        sf.lines += hide;",
    "        sf.qr += qr;",
    "        memcpy(out + o, text + i, e - i);",
    "        o += e - i;",
    "        out[o++] = '" + chr(92) + "n';",
    "        i = e + 1;",
    "    }",
]) + "\n"
src = src[:i] + common + src[j:]
p.write_text(src, encoding="utf-8")

replace_once("loader/preset.c", "return sf.lines + sf.gen;", "return sf.lines;")
p = Path("loader/preset.c")
src = p.read_text(encoding="utf-8")
slash_n = chr(92) + "n"
status_anchor = '            n += snprintf(out + n, cap - (size_t)n, "%d line%s of generator=2 written as generator=0'
if src.count(status_anchor) != 1:
    raise SystemExit("loader/preset.c: expected one legacy status message")
pos = src.index(status_anchor)
start = src.rfind("        if (n > 0 && (size_t)n < cap)", 0, pos)
end_marker = "        break;\n    default:"
end = src.find(end_marker, pos)
if start < 0 or end < 0:
    raise SystemExit("loader/preset.c: could not isolate legacy status message")
new_status = (
    '        if (n > 0 && (size_t)n < cap)\n'
    '            n += snprintf(out + n, cap - (size_t)n, "Generator 2 is LOSSLESS in this build; Generator values stay as written'
    + slash_n + '");\n'
)
src = src[:start] + new_status + src[end:]
# Replace the whole old-file failure message, retaining report/web_qr explanations.
start_marker = '            n = snprintf(out, cap, "settings_file=version %d, and it could NOT be brought to version %d: %s. Its lines "'
else_marker = '        else\n            n = snprintf(out, cap, "settings_file=no version line'
if src.count(start_marker) != 1 or src.count(else_marker) != 1:
    raise SystemExit("loader/preset.c: cannot locate old-file failure status block")
a = src.index(start_marker)
b = src.index(else_marker, a)
new_failure = (
    '            n = snprintf(out, cap, "settings_file=version %d, and it could NOT be brought to version %d: %s. Its lines "\n'
    '                         "stay as written, so %s%sGenerator 2 is LOSSLESS in this build; generator values remain readable'
    + slash_n + '", sf.from, NG_SETTINGS_VERSION,\n'
    '                         sf.state == SF_CUT ? "the file is 8 KiB or more" : "it could not be written",\n'
    '                         sf.from < 3 ? "a line report=0 left by Write Report before version 3 keeps Write Report Off, " : "",\n'
    '                         sf.from < 4 ? "a line web_qr=0 left by the loader before version 4 keeps Phone Settings Off, and "\n'
    '                                     : "");\n'
)
src = src[:a] + new_failure + src[b:]
p.write_text(src, encoding="utf-8")

# Update the migration tests: v6 is current, v7 is a later file, and generator=2 is preserved.
p = Path("tests/host/extras_test.c")
src = p.read_text(encoding="utf-8")
src = src.replace("version 5", "version 6")
src = src.replace("settings_file=version 6, of a later NG", "settings_file=version 7, of a later NG")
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
    static const char v4[] = "# NG settings file version 4. A line behind # follows NG's default, also a later one. Keep this line.\\n";
    snprintf(text, sizeof text, "%s#generator=2\\ngenerator=2\\n  generator = +2  # mine\\nweb_qr=0\\ngenerator=1x\\n", v4);
    put_file("settings.txt", text);
    EXPECT(ng_settings_load(path("settings.txt"), &cfg, NG_MODEL_PRO) == 1 && cfg.generator == 2 && cfg.web_qr == 0);
    EXPECT(ng_settings_migrate(path("settings.txt")) == 0);
    EXPECT(file_text("settings.txt", out, sizeof out) > 0 &&
           !strcmp(out, NG_SETTINGS_MARK_LINE "#generator=2\\ngenerator=2\\n  generator = +2  # mine\\nweb_qr=0\\n"
                        "generator=1x\\n"));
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
        int k = snprintf(big, sizeof big, "%sgenerator=2\\n", v4);
        while (k < 8300)
            k += snprintf(big + k, sizeof big - (size_t)k, "# a long comment line of the player's own, to make the file big\\n");
        put_file("settings.txt", big);
        EXPECT(ng_settings_migrate(path("settings.txt")) == -1 && file_text("settings.txt", out, sizeof out) == k);
        EXPECT(ng_settings_file_status(line, sizeof line) > 0 &&
               strstr(line, "settings_file=version 4, and it could NOT be brought to version 6") &&
               strstr(line, "Generator 2 is LOSSLESS in this build") && !strstr(line, "web_qr") && !strstr(line, "Write Report"));
        EXPECT(ng_settings_load(path("settings.txt"), &cfg, NG_MODEL_PRO) == 0 && cfg.generator == 2);
    }
    /* A damaged file with many old version lines still follows the bounded rewrite rules. */
    for (int pass = 0; pass < 2; pass++) {
        const int lines = pass == 0 ? 125 : 126;
        static char many[8192];
        static char migrated[8192 + 8192 / 2 + 512];
        int k = 0;
        for (int i = 0; i < lines; i++)
            k += snprintf(many + k, sizeof many - (size_t)k, "# NG settings file version 4\\n");
        put_file("settings.txt", many);
        const int rc = ng_settings_migrate(path("settings.txt"));
        const long now = file_text("settings.txt", migrated, sizeof migrated);
        EXPECT(ng_settings_file_status(line, sizeof line) > 0);
        if (pass == 0)
            EXPECT(rc == 0 && now == 125 * (long)(sizeof NG_SETTINGS_MARK_LINE - 1) && !strncmp(migrated, NG_SETTINGS_MARK_LINE,
                   sizeof NG_SETTINGS_MARK_LINE - 1) && strstr(line, "settings_file=version 6 since this loader's start"));
        else
            EXPECT(rc == -1 && now == k && !strcmp(migrated, many) &&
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
# Add a read-only Credits section to the existing FGNG Settings web interface.
# This is presentation only: it creates no switch and does not modify the in-game menu.
replace_once(
    "web/index.html",
    '<div id="list"></div>',
    """<div id="list">
  <section id="s-credits">
    <h2>Credits</h2>
    <div class="card">
      <div class="row">
        <div class="top"><div class="name"><a href="https://github.com/johnnybarroso" target="_blank" rel="noopener" style="color:var(--mark)">Johnny Barroso</a> <small>Community integration · <a href="https://github.com/johnnybarroso" target="_blank" rel="noopener" style="color:var(--mark)">@johnnybarroso</a></small></div></div>
        <p class="desc">Integrated the GTA VI multi-version architecture with the LSFG4 backend; integrated the Generator selector; adapted the web interface; handled package integration and documentation; created automated build and validation workflows; and performed QA on real PS5 hardware.</p>
      </div>
      <div class="row">
        <div class="top"><div class="name"><a href="https://github.com/Swordpdf" target="_blank" rel="noopener" style="color:var(--mark)">Swordpdf</a> <small>Original FGNG project</small></div></div>
        <p class="desc">Created the original FGNG project and its main system architecture.</p>
      </div>
      <div class="row">
        <div class="top"><div class="name"><a href="https://github.com/bsk193" target="_blank" rel="noopener" style="color:var(--mark)">bsk193</a> <small>LSFG4 backend</small></div></div>
        <p class="desc">Developed the LSFG4 backend integrated by this community port.</p>
      </div>
      <div class="row">
        <div class="top"><div class="name"><a href="https://github.com/jamesst20" target="_blank" rel="noopener" style="color:var(--mark)">jamesst20</a> <small>GTA VI profile and multi-version architecture</small></div></div>
        <p class="desc">Developed the GTA VI profile and multi-version architecture, including <a href="https://github.com/Swordpdf/ps5-fgng/pull/279" target="_blank" rel="noopener" style="color:var(--mark)">PR #279</a> and <a href="https://github.com/Swordpdf/ps5-fgng/pull/281" target="_blank" rel="noopener" style="color:var(--mark)">PR #281</a>.</p>
      </div>
    </div>
  </section>
</div>""",
)
replace_once(
    "web/index.html",
    "  const used = new Set();\n  T.sections.forEach((sec) => {",
    "  const used = new Set();\n  nav($(\"s-credits\"), \"Credits\");\n  T.sections.forEach((sec) => {",
)


# Add read-only Credits rows to the native menu without adding fields to struct ng_cfg.
# NG_INFO is presentation metadata: it has no persistent setting and consumes no shared-memory bytes.
replace_once(
    "switches/switches.def",
    """NG_MENU(graphics_forget, "Forget Graphics Changes", "On: your changes on FGNG Graphics are forgotten, and the next game start has the game's own values there. Then Off again.", "", LIVE)""",
    """NG_MENU(graphics_forget, "Forget Graphics Changes", "On: your changes on FGNG Graphics are forgotten, and the next game start has the game's own values there. Then Off again.", "", LIVE)
NG_SECTION(credits, "Credits")
NG_INFO(credit_johnny, "Johnny Barroso", "Community port: GTA VI multi-version support, LSFG4 integration, Generator selector, web interface, build automation and QA.")
NG_INFO(credit_swordpdf, "Swordpdf", "Created the original FGNG project, its core frame-generation logic and main architecture.")
NG_INFO(credit_bsk193, "bsk193", "Developed the LSFG4 backend used by this community integration.")
NG_INFO(credit_jamesst20, "jamesst20", "Contributed GTA VI multi-version profiles and upstream PRs #279 and #281.")""",
)

# Teach the native menu generator about immutable informational rows.
replace_once(
    "switches/switches.def",
    """#ifndef NG_SECTION
#define NG_SECTION(id, title)
#endif""",
    """#ifndef NG_SECTION
#define NG_SECTION(id, title)
#endif
#ifndef NG_INFO
#define NG_INFO(name, label, text)
#endif""",
)

replace_once(
    "tools/gen_gametab.py",
    "MENU = re.compile(r'^NG_MENU\\(\\s*(\\w+)\\s*,\\s*\"([^\"]*)\"\\s*,\\s*\"([^\"]*)\"\\s*,\\s*\"([^\"]*)\"\\s*,\\s*(LIVE|START)\\s*\\)\\s*$')",
    "MENU = re.compile(r'^NG_MENU\\(\\s*(\\w+)\\s*,\\s*\"([^\"]*)\"\\s*,\\s*\"([^\"]*)\"\\s*,\\s*\"([^\"]*)\"\\s*,\\s*(LIVE|START)\\s*\\)\\s*$')\nINFO = re.compile(r'^NG_INFO\\(\\s*(\\w+)\\s*,\\s*\"([^\"]*)\"\\s*,\\s*\"([^\"]*)\"\\s*\\)$')",
)
replace_once(
    "tools/gen_gametab.py",
    "            menus[name] = dict(label=label, text=text, values=values, when=when, section=section)\n            filled.add(section[0])\n    if section and section[0] not in filled:",
    "            menus[name] = dict(label=label, text=text, values=values, when=when, section=section)\n            filled.add(section[0])\n        elif line.startswith(\"NG_INFO(\"):\n            m = INFO.match(line)\n            if not m:\n                sys.exit(f\"{path}:{number}: cannot read this NG_INFO line\")\n            name, label, text = m.groups()\n            if name in menus or not section:\n                sys.exit(f\"{path}:{number}: NG_INFO for {name}: duplicate row or no NG_SECTION above it\")\n            menus[name] = dict(label=label, text=text, values=\"\", when=\"LIVE\", section=section, info=True)\n            filled.add(section[0])\n    if section and section[0] not in filled:",
)
replace_once(
    "tools/gen_gametab.py",
    "        s = by_name.get(name)\n        if not s or s[\"cls\"] == \"DEBUG\":\n            continue\n        restart = m[\"when\"] == \"START\"\n        r = dict(name=s[\"name\"], label=m[\"label\"] + (RESTART_MARK if restart else \"\"), restart=restart, values=None,",
    "        info = bool(m.get(\"info\"))\n        s = dict(name=name, cls=\"INFO\", default=0, min=0, max=0) if info else by_name.get(name)\n        if not s or s[\"cls\"] == \"DEBUG\":\n            continue\n        restart = m[\"when\"] == \"START\"\n        r = dict(name=s[\"name\"], info=info, label=m[\"label\"] + (RESTART_MARK if restart else \"\"), restart=restart, values=None,",
)
replace_once(
    "tools/gen_gametab.py",
    "        d = by_name[r[\"name\"]][\"default\"]\n        r[\"row_default\"] = float(r[\"values\"].index(d) if r[\"values\"] and d in r[\"values\"] else 0 if r[\"values\"] else d)",
    "        d = 0 if r.get(\"info\") else by_name[r[\"name\"]][\"default\"]\n        r[\"row_default\"] = float(r[\"values\"].index(d) if r[\"values\"] and d in r[\"values\"] else 0 if r[\"values\"] else d)",
)
replace_once(
    "tools/gen_gametab.py",
    "        L.append(f\"    {{ \\\"{r['name']}\\\", offsetof(struct ng_cfg, {r['name']}), {r['word']:#x}, \"\n                 f\"{1 if r['kind'] == 'toggle' else 4}, {int(r['restart'])}, {r['min']}, {r['max']}, \"",
    "        offset = \"0xffffu\" if r.get(\"info\") else f\"offsetof(struct ng_cfg, {r['name']})\"\n        L.append(f\"    {{ \\\"{r['name']}\\\", {offset}, {r['word']:#x}, \"\n                 f\"{1 if r['kind'] == 'toggle' else 4}, {int(r['restart'])}, {r['min']}, {r['max']}, \"",
)
replace_once(
    "loader/gametab.c",
    "static int32_t *field(struct ng_cfg *cfg, const struct ng_gametab_row *r)\n{\n    return (int32_t *)((char *)cfg + r->offset);\n}",
    "static int32_t *field(struct ng_cfg *cfg, const struct ng_gametab_row *r)\n{\n    if (r->offset == 0xffffu) {\n        static int32_t information_only;\n        return &information_only;\n    }\n    return (int32_t *)((char *)cfg + r->offset);\n}",
)

replace_once(
    "tests/host/gametab_gen_test.py",
    "    for m in re.finditer(r'\\{ \"(\\w+)\", offsetof\\(struct ng_cfg, (\\w+)\\), (0x[0-9a-f]+), (\\d), (\\d), (-?\\d+), (-?\\d+), (\\w+), (0x[0-9a-f]+), ([01]), (0x[0-9a-f]+), ([01]), (0x[0-9a-f]+), (0x[0-9a-f]+), (0x[0-9a-f]+) \\}', body):",
    "    for m in re.finditer(r'\\{ \"(\\w+)\", (offsetof\\(struct ng_cfg, \\w+\\)|0xffffu), (0x[0-9a-f]+), (\\d), (\\d), (-?\\d+), (-?\\d+), (\\w+), (0x[0-9a-f]+), ([01]), (0x[0-9a-f]+), ([01]), (0x[0-9a-f]+), (0x[0-9a-f]+), (0x[0-9a-f]+) \\}', body):",
)
replace_once(
    "tests/host/gametab_gen_test.py",
    "        expect(field == name, f\"row {name}: its member is the switch's own field, not {field}\")",
    "        expect((field == \"0xffffu\") == name.startswith(\"credit_\") and\n               (field == \"0xffffu\" or field == f\"offsetof(struct ng_cfg, {name})\"),\n               f\"row {name}: only informational Credits rows omit a config field\")",
)

# The native Credits entries are fixed 0..0 information rows, not adjustable numeric settings.
# Teach the upstream generator tests to accept that fixed range and include these rows in the table census.
replace_once(
    "tests/host/gametab_gen_test.py",
    '''            expect(typ == vi["TYPE_U32"] and r["kind"] == vi["KIND_SLIDER"] and r["step"] == 1 and r["max"] > r["min"],
                   f"block {b:#x}: number row")''',
    '''            expect(typ == vi["TYPE_U32"] and r["kind"] == vi["KIND_SLIDER"] and r["step"] == 1 and r["max"] >= r["min"],
                   f"block {b:#x}: number or fixed information row")''',
)
replace_once(
    "tests/host/gametab_gen_test.py",
    'NUMBER_ROWS = {"hud": (0, 2), "sharpen": (0, 100), "counter_box": (0, 100), "queue": (1, 4), "live_render": (0, 2)}',
    'NUMBER_ROWS = {"hud": (0, 2), "sharpen": (0, 100), "counter_box": (0, 100), "queue": (1, 4), "live_render": (0, 2), '
    '"credit_johnny": (0, 0), "credit_swordpdf": (0, 0), "credit_bsk193": (0, 0), "credit_jamesst20": (0, 0)}',
)
replace_once(
    "tests/host/gametab_gen_test.py",
    'expect(len(plain) == 48 and {r["name"] for r in plain if r["kind"] == "stepper"} == set(steppers) and',
    'expect(len(plain) == 52 and {r["name"] for r in plain if r["kind"] == "stepper"} == set(steppers) and',
)
replace_once(
    "tests/host/gametab_gen_test.py",
    '"the 48 rows: 17 Steppers with names, 5 numbers, the rest toggles"',
    '"the 52 rows: 17 Steppers with names, 9 numbers or fixed information rows, the rest toggles"',
)

# Normalize each profile by its own .version field. The LSFG4 source file can retain both
# historical profile initializers after PR #281 moves them into version-specific folders.
expected_title_ids = {
    "01.002.001": ("PPSA38500",),
    "01.003.001": ("PPSA01547", "PPSA38500"),
}
allowed_versions_by_folder = {
    "01.002.001": {"01.002.001", "01.003.001"},
    "01.003.001": {"01.003.001"},
}
for folder_version, allowed_versions in allowed_versions_by_folder.items():
    profile = Path("games/gta6") / folder_version / "game.c"
    source = profile.read_text(encoding="utf-8")
    starts = list(re.finditer(r'(?m)^const struct ng_game\s+([A-Za-z_]\w*)\s*=\s*\{', source))
    if not starts:
        raise SystemExit(f"{profile}: no ng_game profile initializer found")

    seen_versions = set()
    updates = []
    for match in starts:
        block_start = match.start()
        block_end = source.find("\n};", match.end())
        if block_end < 0:
            raise SystemExit(f"{profile}: unterminated profile {match.group(1)}")
        block_end += len("\n};")
        block = source[block_start:block_end]

        version_match = re.search(r'(?m)^[ \t]*\.version[ \t]*=[ \t]*"([^"]+)"[ \t]*,', block)
        if not version_match:
            raise SystemExit(f"{profile}: {match.group(1)} has no .version field")
        game_version = version_match.group(1)
        if game_version not in allowed_versions:
            raise SystemExit(f"{profile}: unexpected profile version {game_version}")
        if game_version in seen_versions:
            raise SystemExit(f"{profile}: duplicate profile version {game_version}")
        seen_versions.add(game_version)
        expected_ids = expected_title_ids[game_version]

        title_ids_pattern = re.compile(r'(?m)^([ \t]*)\.title_ids[ \t]*=\s*\{([^}]*)\},')
        current_ids = list(title_ids_pattern.finditer(block))
        legacy_ids = list(re.finditer(r'(?m)^[ \t]*\.title_id[ \t]*=', block))
        legacy_more = list(re.finditer(r'(?m)^[ \t]*\.title_more[ \t]*=', block))

        if current_ids:
            if len(current_ids) != 1 or legacy_ids or legacy_more:
                raise SystemExit(f"{profile}: {match.group(1)} has mixed title ID initializers")
            parsed_ids = tuple(re.findall(r'"([^"]+)"', current_ids[0].group(2)))
            if parsed_ids != expected_ids:
                raise SystemExit(f"{profile}: {match.group(1)} title_ids are {parsed_ids}, expected {expected_ids}")
        else:
            if len(legacy_ids) != 1:
                raise SystemExit(
                    f"{profile}: {match.group(1)} expected one legacy title_id, found {len(legacy_ids)}"
                )
            if len(legacy_more) > 1:
                raise SystemExit(f"{profile}: {match.group(1)} has multiple title_more initializers")
            ids_text = ", ".join(f'"{title}"' for title in expected_ids)
            block, count = re.subn(
                r'(?m)^([ \t]*)\.title_id[ \t]*=[ \t]*"[^"]+"[ \t]*,[^\r\n]*(?:\r?\n|$)',
                lambda item: f'{item.group(1)}.title_ids = {{ {ids_text} }},\n',
                block,
                count=1,
            )
            if count != 1:
                raise SystemExit(f"{profile}: could not replace {match.group(1)} title_id")
            block, more_count = re.subn(
                r'(?ms)^[ \t]*\.title_more[ \t]*=[ \t]*\{.*?\}[ \t]*,[^\r\n]*(?:\r?\n|$)',
                "",
                block,
            )
            if more_count != len(legacy_more):
                raise SystemExit(f"{profile}: could not remove {match.group(1)} title_more")
            if re.search(r'(?m)^[ \t]*\.title_(?:id|more)[ \t]*=', block):
                raise SystemExit(f"{profile}: legacy title ID fields remain in {match.group(1)}")

        updates.append((block_start, block_end, block))

    required_version = folder_version
    if required_version not in seen_versions:
        raise SystemExit(f"{profile}: missing required profile version {required_version}")
    for block_start, block_end, block in reversed(updates):
        source = source[:block_start] + block + source[block_end:]
    profile.write_text(source, encoding="utf-8")

# Restore the LSFG4 1.0.1 512 MiB budget reduction and known VI-Patch reservations
# on the newly split 01.003.001 profile. Keep PR #281's version-specific marks and layout.
replace_once(
    "games/gta6/01.003.001/game.c",
    "    .budget_lowered = 0x145c00000ull,",
    "    .budget_lowered = 0x165c00000ull,",
)
replace_once(
    "games/gta6/01.003.001/game.c",
    "    .pad_known = { { 0, 0 } },",
    """    .pad_known = {
        { 0x8eca220, 76 },  /* VI-Patch: ultrawide */
        { 0x8eca270, 302 }, /* VI-Patch: field of view (NG's own, fov-*, has its code at its start: one or the other) */
        { 0x8eca400, 506 }, /* VI-Patch: weather fix */
        { 0x8ecb880, 79 },  /* VI-Patch: hidden settings */
        { 0x8ecbfa8, 80 },  /* VI-Patch: field of view */
        { 0x8ecb8d0, 129 }, /* VI-Patch: hidden settings, its tab hook */
        { 0x8ecb954, 62 },  /* VI-Patch: hidden settings, its register hook */
    },""",
)
replace_once(
    "games/gta6/01.003.001/game.c",
    "    .pad_seen = { { 0, 0 } },",
    """    .pad_seen = {
        { 0x8ec9400, 331 }, /* VI-Patch: hidden settings, its names cave */
        { 0x8ec954c, 49 },  /* VI-Patch: hidden settings, its own tab's lookup */
    },""",
)

# Regenerate each supported GTA VI profile before host tests and payload compilation.
for version in ("01.002.001", "01.003.001"):
    game_dir = Path("games/gta6") / version
    subprocess.run(
        [sys.executable, "tools/gen_gametab.py", "switches/switches.def", str(game_dir), str(game_dir / "gametab_gen.c")],
        check=True,
    )

print("LSFG4 Generator selector: MOTION=0, FSR3=1, LOSSLESS=2")