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
makefile_path = Path("Makefile")
makefile = makefile_path.read_text(encoding="utf-8")

path_moves = (
    ("games/gta6/patches_vipatch_1003.c", ""),
    ("games/gta6/patches_1003.c", "games/gta6/01.003.001/patches.c"),
    ("games/gta6/1003/gametab_gen.c", "games/gta6/01.003.001/gametab_gen.c"),
    ("games/gta6/patches_vipatch.c", "games/gta6/01.002.001/patches_vipatch.c"),
    ("games/gta6/patches_gen.c", "games/gta6/01.002.001/patches_gen.c"),
    ("games/gta6/patches.c", "games/gta6/01.002.001/patches.c"),
    ("games/gta6/gametab_gen.c", "games/gta6/01.002.001/gametab_gen.c"),
    ("games/gta6/gametab_vipatch.py", "games/gta6/01.002.001/gametab_vipatch.py"),
    ("games/gta6/gametab_caves.S", "games/gta6/01.002.001/gametab_caves.S"),
    ("games/gta6/graphics_titles.py", "games/gta6/01.002.001/graphics_titles.py"),
    ("games/gta6/gametab.py", "games/gta6/01.002.001/gametab.py"),
    ("games/gta6/patch_stock.txt", "games/gta6/01.002.001/patch_stock.txt"),
    ("games/gta6/game.c", "games/gta6/01.002.001/game.c"),
)
for old_path, new_path in path_moves:
    if old_path in makefile:
        makefile = makefile.replace(old_path, new_path)

# The 01.003.001 patch generator is a generated source in the version-folder layout.
old_v3_patch = "games/gta6/01.003.001/patches.c"
if makefile.count(old_v3_patch) != 1:
    raise SystemExit("Makefile: expected one 01.003.001 patch table entry")
makefile = makefile.replace(
    old_v3_patch,
    old_v3_patch + " games/gta6/01.003.001/patches_gen.c",
)

# Both version-specific game profiles belong in the loader and multi-version tests.
life_line = "LIFE_C     := loader/life.c loader/blackbox.c\n"
game_line = "GAME_C     := games/gta6/01.002.001/game.c games/gta6/01.003.001/game.c\n"
if "GAME_C     :=" not in makefile:
    if makefile.count(life_line) != 1:
        raise SystemExit("Makefile: could not locate the LIFE_C declaration")
    makefile = makefile.replace(life_line, life_line + game_line)
elif game_line.rstrip("\n") not in makefile:
    raise SystemExit("Makefile: GAME_C exists but does not contain both GTA VI profiles")
makefile = makefile.replace(
    "games/games.c games/gta6/01.002.001/game.c",
    "games/games.c $(GAME_C)",
)
# The general-purpose profile list is also required by the loader link.
loader_profile = "games/games.c games/gta6/01.002.001/game.c"
if loader_profile in makefile:
    makefile = makefile.replace(loader_profile, "games/games.c $(GAME_C)")

# The two patch/menu host tests must link both version profiles, not only 01.002.001.
for old_fragment in (
    "loader/place.c games/gta6/01.002.001/game.c $(SWITCH_SRC)",
    "loader/place.c games/gta6/01.002.001/game.c $(COMMON_C)",
    "loader/place.c games/gta6/01.002.001/game.c $(COMMON_C) $(PAUSE_IMAGE_C)",
):
    if old_fragment in makefile:
        makefile = makefile.replace(old_fragment, old_fragment.replace(
            "games/gta6/01.002.001/game.c", "$(GAME_C)"
        ))
makefile = makefile.replace(
    "$(wildcard loader/*.h common/*.h games/gta6/*.h)",
    "$(wildcard loader/*.h common/*.h games/gta6/*/*.h)",
)

# Regenerate the two Settings-menu tables independently; normalize either merge-side form.
makefile = makefile.replace(
    "switches/switches.def games/gta6 ",
    "switches/switches.def games/gta6/01.002.001 ",
)
v2_gametab_generator = "$(PY) tools/gen_gametab.py switches/switches.def games/gta6/01.002.001 games/gta6/01.002.001/gametab_gen.c"
v3_gametab_generator = "$(PY) tools/gen_gametab.py switches/switches.def games/gta6/01.003.001 games/gta6/01.003.001/gametab_gen.c"
if v2_gametab_generator not in makefile:
    raise SystemExit("Makefile: 01.002.001 gametab generator rule is missing")
if v3_gametab_generator not in makefile:
    if makefile.count(v2_gametab_generator) != 1:
        raise SystemExit("Makefile: cannot locate one 01.002.001 generator command to extend")
    makefile = makefile.replace(
        v2_gametab_generator,
        v2_gametab_generator + "\n\t" + v3_gametab_generator,
    )
test_v2 = "tests/host/gametab_gen_test.py switches/switches.def games/gta6/01.002.001 games/gta6/01.002.001/gametab_gen.c"
if test_v2 not in makefile:
    raise SystemExit("Makefile: gametab generator test is not bound to the 01.002.001 profile")

# The version/title test may already be present from PR #281; add only what is missing.
version_target = "$(BUILD)/host/versions_test.ok"
version_rule_anchor = "# FGNG's rows in the game's Settings menu: the loader side against a stand-in game"
version_rule_marker = "$(BUILD)/host/versions_test.ok: tests/host/versions_test.c"
if version_target not in makefile:
    version_gate = "$(BUILD)/host/post_test.ok $(BUILD)/host/send_test.ok $(BUILD)/host/rest_test.ok"
    if makefile.count(version_gate) != 1:
        raise SystemExit("Makefile: host test gate insertion point not found")
    makefile = makefile.replace(version_gate, version_gate + " " + version_target)
if version_rule_marker not in makefile:
    if makefile.count(version_rule_anchor) != 1:
        raise SystemExit("Makefile: versions_test rule insertion point not found")
    version_rule = """# One game at several versions and under several title IDs: real profiles and patch tables.
$(BUILD)/host/versions_test.ok: tests/host/versions_test.c $(PATCH_C) loader/place.c games/games.c $(GAME_C) $(SWITCH_SRC) \\
                                $(wildcard loader/*.h common/*.h games/gta6/*/*.h)
	@mkdir -p $(@D)
	$(HOSTCC) -O1 -g $(WARN) -o $(@:.ok=) tests/host/versions_test.c $(PATCH_C) loader/place.c games/games.c $(GAME_C) $(COMMON_C)
	$(@:.ok=) $(@D)/versions_test.d
	@touch $@

"""
    makefile = makefile.replace(version_rule_anchor, version_rule + version_rule_anchor)
if version_target not in makefile or version_rule_marker not in makefile:
    raise SystemExit("Makefile: multi-version test is not both defined and mandatory")

# Inject tests cover both profiles just as the loader does.
makefile = makefile.replace(
    "games/games.c games/gta6/01.002.001/game.c",
    "games/games.c $(GAME_C)",
)

# Refuse to leave any of the removed root-level GTA VI source paths in active Makefile rules.
legacy_patterns = (
    "games/gta6/game.c",
    "games/gta6/patches.c",
    "games/gta6/patches_gen.c",
    "games/gta6/patches_vipatch.c",
    "games/gta6/patches_1003.c",
    "games/gta6/patches_vipatch_1003.c",
    "games/gta6/gametab_gen.c",
    "games/gta6/1003/",
    "games/gta6/gametab.py",
    "games/gta6/gametab_vipatch.py",
    "games/gta6/gametab_caves.S",
    "games/gta6/graphics_titles.py",
)
remaining = [path for path in legacy_patterns if path in makefile]
if remaining:
    raise SystemExit("Makefile: obsolete GTA VI paths remain: " + ", ".join(remaining))
if "$(GAME_C)" not in makefile or "games/gta6/01.003.001/patches_gen.c" not in makefile:
    raise SystemExit("Makefile: versioned profile/source lists are incomplete")
# Avoid leaving trailing spaces when a source entry is appended to a continued Makefile line.
makefile = re.sub(r"[ \t]+(?=\r?$)", "", makefile, flags=re.MULTILINE)
makefile_path.write_text(makefile, encoding="utf-8")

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