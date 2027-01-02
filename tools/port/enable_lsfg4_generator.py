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
    # Insert the multi-version test into the actual top-level `test:` prerequisites.
    # The pinned LSFG4 Makefile ends this list with post_test.ok and send_test.ok;
    # other revisions may add/remove prerequisites, so do not depend on a stale
    # three-item literal from a different Makefile generation.
    test_match = re.search(r"(?ms)^test:[^\n]*(?:\n[ \t]+[^\n]*)*", makefile)
    if not test_match:
        raise SystemExit("Makefile: top-level test target not found")
    test_block = test_match.group(0)
    send_gate = "$(BUILD)/host/send_test.ok"
    if test_block.count(send_gate) != 1:
        raise SystemExit("Makefile: expected one send_test prerequisite in test target")
    test_block = test_block.replace(send_gate, send_gate + " " + version_target, 1)
    makefile = makefile[:test_match.start()] + test_block + makefile[test_match.end():]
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

# Complete PR #281's multi-title ABI port where LSFG4's overlapping hunks kept legacy fields.
# Keep the LSFG4 loader lifecycle and build probing; only replace title enumeration/identity.
const_header = Path("common/ng_game.h")
header = const_header.read_text(encoding="utf-8")
if "const char *title_ids[NG_GAME_TITLES];" not in header:
    header, header_count = re.subn(
        r'(?ms)^    const char \*title_id;.*?^    const char \*version;',
        '    const char *title_ids[NG_GAME_TITLES];\n    const char *version;',
        header,
        count=1,
    )
    if header_count != 1:
        raise SystemExit("common/ng_game.h: could not migrate title_id/title_more to title_ids[]")
    const_header.write_text(header, encoding="utf-8")
title_limit = re.findall(r"(?m)^#define NG_GAME_TITLES\\s+(\\d+)\\s*$", header)
if not title_limit:
    include_anchor = "#include <stdint.h>\\n"
    if header.count(include_anchor) != 1:
        raise SystemExit("common/ng_game.h: cannot locate the include block for NG_GAME_TITLES")
    header = header.replace(
        include_anchor,
        include_anchor + "\\n/* Maximum number of regional/edition Title IDs supported by one game profile. */\\n#define NG_GAME_TITLES 4\\n",
        1,
    )
    const_header.write_text(header, encoding="utf-8")
elif title_limit != ["4"]:
    raise SystemExit(f"common/ng_game.h: expected NG_GAME_TITLES=4, found {title_limit}")

inject_path = Path("loader/inject.c")
inject = inject_path.read_text(encoding="utf-8")
if "static char found_title[16];" not in inject:
    old_log_state = "static char other_logged[16], build_logged[16];"
    if inject.count(old_log_state) != 1:
        raise SystemExit("loader/inject.c: could not locate title/version log state")
    inject = inject.replace(
        old_log_state,
        old_log_state + "\nstatic char found_title[16]; /* system title ID of the detected game */",
        1,
    )

old_loop = """            for (unsigned g = 0; g < ng_game_count; g++) {
                const int more = sizeof ng_games[g]->title_more / sizeof ng_games[g]->title_more[0];
                for (int k = -1; k < more; k++) { /* title_id, then title_more */
                    const char *title = k < 0 ? ng_games[g]->title_id : ng_games[g]->title_more[k];
"""
new_loop = """            for (unsigned g = 0; g < ng_game_count; g++) {
                for (unsigned k = 0; k < NG_GAME_TITLES && ng_games[g]->title_ids[k]; k++) {
                    const char *title = ng_games[g]->title_ids[k];
"""
if old_loop in inject:
    inject = inject.replace(old_loop, new_loop, 1)
elif "ng_games[g]->title_more" in inject or "ng_games[g]->title_id" in inject:
    raise SystemExit("loader/inject.c: unexpected legacy title scan; refusing partial migration")

old_match = """                            *game = ng_games[g];
                            if (k >= 0 && strcmp(other_logged, title)) {
                                snprintf(other_logged, sizeof other_logged, "%s", title);
                                ng_bb("the game runs under title ID %s (pid %d): %s's addresses, each checked before a write",
                                      title, (int)ki->ki_pid, ng_games[g]->title_id);
                            }
"""
new_match = """                            *game = ng_games[g];
                            snprintf(found_title, sizeof found_title, "%s", title);
                            if (strcmp(other_logged, title)) {
                                snprintf(other_logged, sizeof other_logged, "%s", title);
                                ng_bb("the game runs under title ID %s (pid %d): %s profile addresses are checked before a write",
                                      title, (int)ki->ki_pid, ng_games[g]->name);
                            }
"""
if old_match in inject:
    inject = inject.replace(old_match, new_match, 1)
elif "ng_games[g]->title_id" in inject or "k >= 0" in inject:
    raise SystemExit("loader/inject.c: title scan still contains legacy title fields")

old_build = "if (strcmp(v->title_id, game->title_id) || !v->register_stub || rd(pid, base + v->register_stub, jump, 6) != 0)"
new_build = "if (!ng_game_has_title(v, found_title) || !v->register_stub || rd(pid, base + v->register_stub, jump, 6) != 0)"
if old_build in inject:
    inject = inject.replace(old_build, new_build, 1)
elif "v->title_id" in inject or "game->title_id" in inject:
    raise SystemExit("loader/inject.c: build selector still compares legacy title_id fields")

# The legacy primary title field was also used in LSFG4's diagnostic text.
inject = inject.replace("ng_games[g]->title_id", "ng_games[g]->name")
inject = re.sub(
    r'if \(strcmp\(v->title_id, game->title_id\) \|\|',
    "if (!ng_game_has_title(v, found_title) ||",
    inject,
)
legacy_refs = re.findall(r'->title_(?:id|more)\b', inject)
if legacy_refs:
    raise SystemExit(f"loader/inject.c: {len(legacy_refs)} legacy title field access(es) remain")
inject_path.write_text(inject, encoding="utf-8")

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
        # The LSFG4-era source can leave both initializers in the renamed 01.002.001 file.
        # Keep only the profile matching this directory; 01.003.001 has its own upstream file.
        if game_version != folder_version:
            updates.append((block_start, block_end, ""))
            continue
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
    source = source.rstrip() + "\n"
    profile.write_text(source, encoding="utf-8")
    written_versions = re.findall(r'(?m)^[ \t]*\.version[ \t]*=[ \t]*"([^"]+)"[ \t]*,', source)
    if written_versions != [folder_version]:
        raise SystemExit(f"{profile}: expected exactly [{folder_version}], found {written_versions}")

# Restore/retain the LSFG4 1.0.1 512 MiB budget reduction on both version profiles.
for budget_profile in ("01.002.001", "01.003.001"):
    budget_path = Path("games/gta6") / budget_profile / "game.c"
    budget_source = budget_path.read_text(encoding="utf-8")
    pr_budget = "    .budget_lowered = 0x145c00000ull,"
    lsfg_budget = "    .budget_lowered = 0x165c00000ull,"
    if lsfg_budget in budget_source:
        if budget_source.count(lsfg_budget) != 1:
            raise SystemExit(f"{budget_path}: duplicated LSFG4 budget initializer")
    elif budget_source.count(pr_budget) == 1:
        budget_source = budget_source.replace(pr_budget, lsfg_budget, 1)
        budget_path.write_text(budget_source, encoding="utf-8")
    else:
        raise SystemExit(f"{budget_path}: expected the PR or LSFG4 budget initializer exactly once")

# Restore known VI-Patch memory reservations on the newly split 01.003.001 profile.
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

# Rebuild the patch subsystem from the exact PR #281 revision. The previous merge left
# loader/patch.c and ng_patch_set split between two incompatible ABIs.
refs_text = Path("../upstream-refs.txt").read_text(encoding="utf-8")
profile_ref_match = re.search(r"(?m)^GTA_PROFILE_HEAD=([0-9a-f]{40})$", refs_text)
if not profile_ref_match:
    raise SystemExit("../upstream-refs.txt: GTA_PROFILE_HEAD is missing")
profile_ref = profile_ref_match.group(1)

def profile_file(path):
    result = subprocess.run(
        ["git", "show", f"{profile_ref}:{path}"],
        check=True, capture_output=True, text=True,
    )
    return result.stdout

def profile_write(path, content):
    target = Path(path)
    target.parent.mkdir(parents=True, exist_ok=True)
    target.write_text(content.rstrip() + "\n", encoding="utf-8")

def patch_text_once(content, old, new, label):
    count = content.count(old)
    if count != 1:
        raise SystemExit(f"{label}: expected one source anchor, found {count}: {old!r}")
    return content.replace(old, new, 1)

# The PR's struct binds one patch table to one versioned game profile.
ng_patch_h = profile_file("common/ng_patch.h")
if "    const struct ng_game *game;" not in ng_patch_h:
    ng_patch_h = patch_text_once(
        ng_patch_h,
        "struct ng_patch_set {\n",
        "struct ng_patch_set {\n    const struct ng_game *game; /* the profile the table belongs to: its titles and its version */\n",
        "common/ng_patch.h",
    )
if "int xml_version_must;" not in ng_patch_h:
    ng_patch_h = patch_text_once(
        ng_patch_h,
        '    const char *xml_elf;             /* the program the entries must name ("eboot.bin") */\n',
        '    const char *xml_elf;             /* the program the entries must name ("eboot.bin") */\n'
        '    int xml_version_must;            /* refuse XML entries without AppVer for this version */\n',
        "common/ng_patch.h",
    )
if "struct ng_game;" not in ng_patch_h or "const struct ng_game *game;" not in ng_patch_h:
    raise SystemExit("common/ng_patch.h: versioned game-profile pointer is missing")
profile_write("common/ng_patch.h", ng_patch_h)

# Use the PR's matching PSP Patch System constant and file definitions.
patch_header = profile_file("loader/patch.h")
if "#define NG_PATCH_PSP      4" not in patch_header:
    raise SystemExit("loader/patch.h: expected the multi-title NG_PATCH_PSP limit")
profile_write("loader/patch.h", patch_header)

# Replace the mixed old/new loader wholesale, then restore the LSFG4-only safeguards.
patch_loader = profile_file("loader/patch.c")
patch_loader = patch_text_once(
    patch_loader,
    '        snprintf(shown, sizeof shown, "xml_prospero/%s", slash ? slash + 1 : psp[k]);',
    '        snprintf(shown, sizeof shown, "xml_prospero/%.60s", slash ? slash + 1 : psp[k]);',
    "loader/patch.c bounded XML path display",
)
patch_loader = patch_text_once(
    patch_loader,
    """struct entry {
    struct ng_xml_entry e;
    int file, state;
    int chosen; /* -1 = by xml_patches, else the line xml_<id>=0 or 1 of settings.txt */
    char why[NG_XML_WHY + 48];
};""",
    """struct entry {
    struct ng_xml_entry e;
    int file, state;
    int chosen; /* -1 = by xml_patches, else the line xml_<id>=0 or 1 of settings.txt */
    char why[NG_XML_WHY + 48];
    int wide; /* 1 = its name says it is for an ultrawide screen: off unless its own line asks for it */
};""",
    "loader/patch.c entry structure",
)
patch_loader = patch_text_once(
    patch_loader,
    "/* an entry's state from its file and settings.txt: not usable (why), off or wanted, and its own xml_<id> line */",
    """/* names of entries for a screen wider than 16:9: on a 16:9 one the picture is squeezed */
static int wide_name(const char *name)
{
    static const char *const words[] = { "ultrawide", "ultra wide", "ultra-wide", "21:9", "32:9", "64:27", "5k2k", "21x9", "32x9" };
    const unsigned n = sizeof words / sizeof words[0];
    unsigned i = 0;
    while (i < n && !strcasestr(name, words[i]))
        i++;
    return i < n;
}

/* an entry's state from its file and settings.txt: not usable (why), off or wanted, and its own xml_<id> line */""",
    "loader/patch.c ultrawide name helper",
)
patch_loader = patch_text_once(
    patch_loader,
    '    else if (e->appelf[0] && strcasecmp(e->appelf, set->xml_elf))',
    '    else if (!e->appver[0] && set->xml_version_must)\n'
    '        snprintf(u->why, sizeof u->why, "it names no game version (AppVer): not used on %s", set->game->version);\n'
    '    else if (e->appelf[0] && strcasecmp(e->appelf, set->xml_elf))',
    "loader/patch.c AppVer requirement",
)
patch_loader = patch_text_once(
    patch_loader,
    "        u->state = u->chosen ? X_WANT : X_OFF;\n",
    "        u->state = u->chosen ? X_WANT : X_OFF;\n"
    "    /* one for an ultrawide screen: only by its own line */\n"
    "    u->wide = u->chosen < 0 && u->state == X_WANT && wide_name(e->name);\n"
    "    if (u->wide)\n"
    "        u->state = X_OFF;\n",
    "loader/patch.c ultrawide entry rule",
)
patch_loader = patch_text_once(
    patch_loader,
    """        say("  xml_%08x \\"%s\\": %s%s\\n", u->e.id, u->e.name, u->state == X_NA ? "not usable: " : u->state == X_WANT ? "on" : "off",
            u->state == X_NA ? u->why : u->chosen >= 0 ? " (its line in settings.txt)" : "");""",
    """        say("  xml_%08x \\"%s\\": %s%s\\n", u->e.id, u->e.name, u->state == X_NA ? "not usable: " : u->state == X_WANT ? "on" : "off",
            u->state == X_NA ? u->why
            : u->chosen >= 0 ? " (its line in settings.txt)"
            : u->wide ? " (for an ultrawide screen: on a 16:9 screen the picture is squeezed. Only by its own line in "
                       "settings.txt)"
                      : "");""",
    "loader/patch.c ultrawide entry log",
)
patch_loader = patch_text_once(
    patch_loader,
    """        ADD("xml_%08x=%s%s%.60s (%s); \\"%.48s\\" in %s\\n", u->e.id, state[u->state], why ? ": " : "", why ? u->why : "",
            u->chosen >= 0 ? "set in settings.txt" : "by xml_patches", u->e.name, P.file[u->file].shown);""",
    """        ADD("xml_%08x=%s%s%.60s (%s); \\"%.48s\\" in %s\\n", u->e.id, state[u->state], why ? ": " : "", why ? u->why : "",
            u->chosen >= 0 ? "set in settings.txt" : u->wide ? "ultrawide: only by this line =1 in settings.txt" : "by xml_patches",
            u->e.name, P.file[u->file].shown);""",
    "loader/patch.c ultrawide status detail",
)
patch_loader = patch_text_once(
    patch_loader,
    "int files = 0, folder = 0, play = 0, in = 0, first = -1;",
    "int files = 0, folder = 0, play = 0, in = 0, wide = 0, first = -1;",
    "loader/patch.c ultrawide status counter",
)
patch_loader = patch_text_once(
    patch_loader,
    "        folder += !psp;\n",
    "        folder += !psp;\n        wide += u->wide;\n",
    "loader/patch.c ultrawide status accumulation",
)
patch_loader = patch_text_once(
    patch_loader,
    """    else if (!play)
        n = 0; /* every entry off by its own line */""",
    """    else if (!play)
        n = wide ? snprintf(out, cap, "XML Patches: ultrawide left off, and there is no other patch.")
                 : 0; /* every entry off by its own line */""",
    "loader/patch.c ultrawide empty status",
)
patch_loader = patch_text_once(
    patch_loader,
    """        if (first >= 0 && n > 0 && (size_t)n < cap) {
            const struct entry *u = &P.ent[first];
            n += snprintf(out + n, cap - (size_t)n, " \\"%.32s\\" not: %.60s.", u->e.name,
                          u->why[0] ? u->why : u->state == X_WANT ? "the game's start was not reached" : "refused");
        }
    }
    return n < 0 ? 0 : (size_t)n < cap ? n : (int)cap - 1;""",
    """        if (first >= 0 && n > 0 && (size_t)n < cap) {
            const struct entry *u = &P.ent[first];
            n += snprintf(out + n, cap - (size_t)n, " \\"%.32s\\" not: %.60s.", u->e.name,
                          u->why[0] ? u->why : u->state == X_WANT ? "the game's start was not reached" : "refused");
        }
        if (wide && n > 0 && (size_t)n < cap)
            n += snprintf(out + n, cap - (size_t)n, " Ultrawide left off.");
    }
    return n < 0 ? 0 : (size_t)n < cap ? n : (int)cap - 1;""",
    "loader/patch.c ultrawide status suffix",
)
profile_write("loader/patch.c", patch_loader)

# Use the PR's version-specific tables and descriptors, but retain the LSFG4 1.0.1 rules:
# when NG's launch already lowered the budget, do not apply gpumem a second time.
patch_v2 = profile_file("games/gta6/01.002.001/patches.c")
patch_v3 = profile_file("games/gta6/01.003.001/patches.c")
lsfg_patch_source = subprocess.run(
    ["git", "show", "f981f09cffafd4793fdb184a14f8174a2607e156:games/gta6/patches.c"],
    check=True, capture_output=True, text=True,
).stdout

def c_function_block(source, signature, label):
    start = source.find(signature)
    if start < 0:
        raise SystemExit(f"{label}: function signature not found")
    opening = source.find("{", start)
    if opening < 0:
        raise SystemExit(f"{label}: opening brace not found")
    depth = 0
    for pos in range(opening, len(source)):
        if source[pos] == "{":
            depth += 1
        elif source[pos] == "}":
            depth -= 1
            if depth == 0:
                return source[start:pos + 1]
    raise SystemExit(f"{label}: unterminated function")

lsfg_rules = c_function_block(lsfg_patch_source, "static void rules(", "pinned LSFG4 rules")
lsfg_rules = lsfg_rules.replace(
    "pssr_state(set, env, &pssr_said)",
    "pssr_state(env, &pssr_said)",
)
if "pssr_state(set, env" in lsfg_rules:
    raise SystemExit("pinned LSFG4 rules: unresolved legacy PSSR checker signature")

for version, patch_source in (("01.002.001", patch_v2), ("01.003.001", patch_v3)):
    pr_rules = c_function_block(patch_source, "static void rules(", f"{version} PR rules")
    patch_source = patch_text_once(
        patch_source,
        pr_rules,
        lsfg_rules,
        f"{version} LSFG4 rules restoration",
    )
    if version == "01.002.001":
        patch_v2 = patch_source
    else:
        patch_v3 = patch_source

patch_v3 = patch_text_once(
    patch_v3,
    '    .xml_elf = "eboot.bin",\n',
    '    .xml_elf = "eboot.bin",\n    .xml_version_must = 1,\n',
    "games/gta6/01.003.001/patches.c AppVer requirement",
)
profile_write("games/gta6/01.002.001/patches.c", patch_v2)
profile_write("games/gta6/01.003.001/patches.c", patch_v3)
profile_write("games/patch_sets.c", profile_file("games/patch_sets.c"))
profile_write("games/gametabs.c", profile_file("games/gametabs.c"))
profile_write("games/games.c", profile_file("games/games.c"))

# Retain the pinned LSFG4 XML-ultrawide test and adapt fixtures to PR #281's version split.
patch_test_path = Path("tests/host/patch_test.c")
patch_test = patch_test_path.read_text(encoding="utf-8")
patch_test = patch_text_once(
    patch_test,
    "extern const struct ng_patch_set ng_patch_set_gta6, ng_patch_set_gta6_1003;",
    "extern const struct ng_patch_set ng_patch_set_gta6;\nextern const struct ng_patch_set ng_patch_set_gta6_01_003_001;",
    "tests/host/patch_test.c patch-set declarations",
)
patch_test = patch_text_once(
    patch_test,
    "extern const struct ng_game ng_game_gta6_1003;",
    "extern const struct ng_game ng_game_gta6_01_003_001;",
    "tests/host/patch_test.c V3 game declaration",
)

# ENTRY is bound to AppVer 01.002.001. Add the matching V3 fixture macro.
entry_macro = next((line for line in patch_test.splitlines() if line.startswith("#define ENTRY(name, lines)")), None)
if not entry_macro:
    raise SystemExit("tests/host/patch_test.c: ENTRY macro not found")
entry_v3 = r'''#define ENTRY_V3(name, lines) "<Metadata Title=\"t\" Name=\"" name "\" AppVer=\"01.003.001\" AppElf=\"eboot.bin\"><PatchList>" lines "</PatchList></Metadata>\n"'''
if "ENTRY_V3(name, lines)" not in patch_test:
    patch_test = patch_test.replace(entry_macro, entry_macro + "\n" + entry_v3, 1)

# Remove the obsolete V3 patch-table equivalence block (there is now one table per version).
v3_test_start = patch_test.find("    /* 01.003.001: its table has every patch of 01.002.001's under the same ID")
if v3_test_start >= 0:
    v3_test_end = patch_test.find("\n}\n", v3_test_start)
    if v3_test_end < 0:
        raise SystemExit("tests/host/patch_test.c: end of old V3 patch-table test block not found")
    patch_test = patch_test[:v3_test_start] + patch_test[v3_test_end:]

# Temporary diagnostic for the expected LSFG4 budget state; removed after the next QA run.
budget_expect = '    EXPECT(result("closefix") == 1 && result("gpumem") == 0); /* the launch lowered the budget: not once more */'
budget_debug = """    fprintf(stderr, "DEBUG closefix=%d gpumem=%d v=%s budget=%llx lowered=%llx\\\\n",
            result("closefix"), result("gpumem"), ng_game_gta6.version,
            (unsigned long long)ng_game_gta6.budget_value,
            (unsigned long long)ng_game_gta6.budget_lowered);
"""
if budget_expect in patch_test and "DEBUG closefix=" not in patch_test:
    patch_test = patch_test.replace(budget_expect, budget_debug + budget_expect, 1)

# The pinned LSFG4 test may contain a standalone V3 VI-Patch execution block. Keep V2 coverage.
v3_comment = patch_test.find("01.003.001 ultrawide 21:9, 32:9 and 5K2K")
if v3_comment >= 0:
    v3_code_start = patch_test.rfind("#if defined(__x86_64__)", 0, v3_comment)
    v3_code_end = patch_test.find("/* --- the field of view (fov-110", v3_comment)
    if v3_code_start < 0 or v3_code_end < 0 or v3_code_end <= v3_code_start:
        raise SystemExit("tests/host/patch_test.c: malformed standalone V3 VI-Patch execution block")
    patch_test = patch_test[:v3_code_start] + patch_test[v3_code_end:]
patch_test = patch_test.replace("    ultrawide_01_003_001();\n", "")

# Test each version's Title ID and AppVer independently. A V3 file must not apply to V2;
# the V3 profile may see V2's shared PPSA38500 ID, but its AppVer gate must reject it.
title_start = patch_test.find("    /* both files are read, each once */")
title_end = patch_test.find("    /* an entry for an ultrawide screen:", title_start)
if title_start < 0 or title_end < 0 or title_end <= title_start:
    raise SystemExit("tests/host/patch_test.c: versioned Title ID fixture bounds not found")
versioned_title_tests = r"""    /* each build has its own XML file, Title ID, and AppVer */
    static const char head_v2[] = "<Patch><TitleID><ID>PPSA38500</ID></TitleID>\n";
    static const char head_v3[] = "<Patch><TitleID><ID>PPSA01547</ID></TitleID>\n";
    snprintf(text, sizeof text, "%s%s</Patch>\n", head_v2, ENTRY("of the first", LINE("bytes", "0x00500000", "11")));
    put_file(a, text);
    snprintf(text, sizeof text, "%s%s</Patch>\n", head_v3, ENTRY_V3("of the second", LINE("bytes", "0x00500010", "22")));
    put_file(b, text);
    cfg.xml_patches = 2;

    stock();
    ng_patch_prepare(&cfg, NULL, each, logf, NULL);
    ng_patch_launch(&ng_game_gta6, &io, PRO, 0, 0x8f69300, 1164);
    EXPECT(xml_state("of the first", &w) == 3 && mem[0x100000] == 0x11);
    EXPECT(xml_state("of the second", &w) != 3 && mem[0x100010] == 0);
    EXPECT(status_has("in xml_prospero/PPSA38500.xml"));

    stock();
    set = ng_patch_set_gta6_01_003_001;
    set.print = NULL, set.print_sum = NULL, set.print_count = 0;
    ng_patch_prepare(&cfg, NULL, each, logf, NULL);
    ng_patch_launch(&ng_game_gta6_01_003_001, &io, PRO, 0, 0x8f69300, 1164);
    EXPECT(xml_state("of the first", &w) != 3 && mem[0x100000] == 0);
    EXPECT(xml_state("of the second", &w) == 3 && mem[0x100010] == 0x22);
    EXPECT(status_has("in xml_prospero/PPSA01547.xml"));
    set = ng_patch_set_gta6;
    set.print = NULL, set.print_sum = NULL, set.print_count = 0;
    unlink(b);

    /* a V3-only Title ID cannot be used by the V2 profile */
    put_file(a, "<Patch><TitleID><ID>PPSA01547</ID></TitleID>" ENTRY_V3("other version", LINE("bytes", "0x00500000", "11")) "</Patch>");
    stock();
    ng_patch_prepare(&cfg, NULL, each, logf, NULL);
    ng_patch_launch(&ng_game_gta6, &io, PRO, 0, 0x8f69300, 1164);
    EXPECT(xml_state("other version", &w) != 3 && mem[0x100000] == 0);

    /* an unrelated Title ID is not assigned to either GTA VI profile */
    put_file(a, "<Patch><TitleID><ID>PPSA00001</ID></TitleID>" ENTRY("no ID", LINE("bytes", "0x00500000", "11")) "</Patch>");
    stock();
    ng_patch_prepare(&cfg, NULL, each, logf, NULL);
    ng_patch_launch(&ng_game_gta6, &io, PRO, 0, 0x8f69300, 1164);
    EXPECT(xml_state("no ID", &w) == -1 && mem[0x100000] == 0);

"""
patch_test = patch_test[:title_start] + versioned_title_tests + patch_test[title_end:]

for obsolete in ("ng_patch_set_gta6_1003", "ng_game_gta6_1003", "ultrawide_01_003_001"):
    if obsolete in patch_test:
        raise SystemExit(f"tests/host/patch_test.c: obsolete V3 VI-Patch reference remains: {obsolete}")
if "static void titles_and_wide(void)" not in patch_test or "Ultrawide left off." not in patch_test:
    raise SystemExit("tests/host/patch_test.c: LSFG4 XML-ultrawide coverage was lost")
if "ENTRY_V3(name, lines)" not in patch_test or "ng_patch_set_gta6_01_003_001" not in patch_test:
    raise SystemExit("tests/host/patch_test.c: versioned V3 fixture/test was not installed")
patch_test_path.write_text(patch_test.rstrip() + "\n", encoding="utf-8")

# Refuse any partial/legacy patch ABI after the migration.
if "const struct ng_game *game;" not in ng_patch_h or "xml_version_must" not in ng_patch_h:
    raise SystemExit("common/ng_patch.h: patch-set profile ABI is incomplete")
if patch_loader.count("static int file_lists(") != 1:
    raise SystemExit("loader/patch.c: coherent multi-version loader or LSFG4 spare guard is missing")
if "set->game->version" not in patch_loader or "wide_name(e->name)" not in patch_loader:
    raise SystemExit("loader/patch.c: version/AppVer or ultrawide handling is missing")
if "patches_1003.h" in patch_v2 or "ng_patch_set_gta6_1003" in patch_v2:
    raise SystemExit("GTA VI 01.002.001 patch table still contains legacy V3 code")
if "ng_patch_set_gta6_01_003_001" not in Path("games/patch_sets.c").read_text(encoding="utf-8"):
    raise SystemExit("games/patch_sets.c: 01.003.001 table is not registered")

# Regenerate each supported GTA VI profile before host tests and payload compilation.
for version in ("01.002.001", "01.003.001"):
    game_dir = Path("games/gta6") / version
    subprocess.run(
        [sys.executable, "tools/gen_gametab.py", "switches/switches.def", str(game_dir), str(game_dir / "gametab_gen.c")],
        check=True,
    )

print("LSFG4 Generator selector: MOTION=0, FSR3=1, LOSSLESS=2")