"""Check shipped RPL structures, package declarations and download instructions."""

import base64
import math
from pathlib import Path
import re
import shlex
from urllib.parse import urlparse

PACKAGE = Path(__file__).resolve().parents[2] / "jsfx" / "stagepan"
MODERN = "StagePan-Orchestra-Modern.RPL"
CHAMBER = "StagePan-Orchestra-Chamber.RPL"
ENSEMBLES = "StagePan-Orchestra-Ensembles.RPL"
EXPECTED_MODERN = {"Strings": 22, "Woodwinds": 22, "Brass": 17, "Percussion": 21, "Keys": 6, "Plucked": 7, "Choir": 9}
EXPECTED_CHAMBER = {"Strings": 5, "Woodwinds": 4, "Brass": 2, "Percussion": 2, "Keys": 1, "Plucked": 1}
CHAMBER_STATES = {
    "Chamber - Strings - Violins I": (-72, -28),
    "Chamber - Strings - Violins II": (-40, -6),
    "Chamber - Strings - Violas": (-7, 23),
    "Chamber - Strings - Cellos": (19, 45),
    "Chamber - Strings - Double Bass": (45, 63),
    "Chamber - Woodwinds - Flutes": (-25, -9),
    "Chamber - Woodwinds - Oboes": (-12, 2),
    "Chamber - Woodwinds - Clarinets": (1, 15),
    "Chamber - Woodwinds - Bassoons": (13, 29),
    "Chamber - Brass - Horns": (-42, -20),
    "Chamber - Brass - Trumpets": (18, 36),
    "Chamber - Percussion - Timpani": (-8, 16),
    "Chamber - Percussion - Shared Percussion Station": (30, 50),
    "Chamber - Keys - Piano": (24, 62),
    "Chamber - Plucked - Harp": (-57, -23),
}
FX_LABEL = 'JS: StagePan [solyarisoftware reaper/jsfx/stagepan/stagepan.jsfx]'


def states(bank, prefix):
    text = (PACKAGE / "presets" / bank).read_text(encoding="ascii")
    assert text.splitlines()[0] == f'<REAPER_PRESET_LIBRARY "{FX_LABEL}"'
    matches = re.findall(r'<PRESET `([^`\n]+)`\s+([A-Za-z0-9+/=\s]+?)\s*>', text)
    result = []
    for name, encoded in matches:
        payload = base64.b64decode("".join(encoded.split()), validate=True).decode("ascii")
        tokens = shlex.split(payload)
        assert len(tokens) == 65
        assert tokens[2:64] == ["-"] * 62
        assert tokens[64] == name
        assert name.startswith(prefix + " - ")
        left, right = float(tokens[0]), float(tokens[1])
        assert math.isfinite(left) and math.isfinite(right)
        assert -100 <= left <= right <= 100
        result.append((name, left, right))
    return result


def test_modern_library_has_104_valid_unique_presets():
    folder = PACKAGE / "presets"
    assert {path.name for path in folder.glob("*.RPL")} == {MODERN, CHAMBER, ENSEMBLES}
    all_states = states(MODERN, "Modern")
    assert [name.split(" - ")[1] for name, _, _ in all_states] == [
        group for group, count in EXPECTED_MODERN.items() for _ in range(count)
    ]
    assert len(all_states) == 104
    assert len({name for name, _, _ in all_states}) == 104


def test_ensemble_aliases_share_modern_destinations():
    def bank(file, prefix):
        return {name.split(' - ', 1)[1]: (l, r) for name, l, r in states(file, prefix)}

    modern = bank(MODERN, 'Modern')
    ensembles = bank(ENSEMBLES, 'Ensembles')
    shared = modern.keys() & ensembles.keys()
    assert len(ensembles) == 23
    assert shared == {'Woodwinds - Flutes', 'Woodwinds - Oboes', 'Woodwinds - Clarinets',
                      'Woodwinds - Bassoons', 'Brass - Horns', 'Brass - Trumpets',
                      'Brass - Trombones', 'Plucked - Harps',
                      'Percussion - Pitched Percussion', 'Percussion - Unpitched Percussion',
                      'Percussion - Full Percussion', "Choir - Women's Choir", "Choir - Men's Choir",
                      'Choir - Full Choir'}
    assert all(ensembles[key] == modern[key] for key in shared)


def test_chamber_library_has_15_valid_unique_presets():
    all_states = states(CHAMBER, "Chamber")
    assert [name.split(" - ")[1] for name, _, _ in all_states] == [
        group for group, count in EXPECTED_CHAMBER.items() for _ in range(count)
    ]
    assert len(all_states) == 15
    assert len({name for name, _, _ in all_states}) == 15
    assert {name: (left, right) for name, left, right in all_states} == CHAMBER_STATES


def test_factory_bank_combines_three_libraries_in_order():
    def entries(path):
        return path.read_text(encoding='ascii').splitlines()[1:-1]

    factory = entries(PACKAGE / 'stagepan.jsfx.rpl')
    assert factory == [line for bank in (MODERN, CHAMBER, ENSEMBLES)
                       for line in entries(PACKAGE / 'presets' / bank)]


def test_package_provides_factory_bank_and_recovery_libraries():
    source = (PACKAGE / "stagepan.jsfx").read_text(encoding="utf-8")
    provides = source.split("// @provides\n", 1)[1].split("// @about", 1)[0]
    assert provides.strip() == ("//   [effect] stagepan.jsfx.rpl\n"
                                f"//   [effect] presets/{MODERN}\n"
                                f"//   [effect] presets/{CHAMBER}\n"
                                f"//   [effect] presets/{ENSEMBLES}")
    assert "@metapackage" not in source
    assert not any(path.name.lower().endswith(".jsfx.rpl") for path in (PACKAGE / "presets").iterdir())
    # @about is package-wide, including old releases: availability must be explicit.
    assert "Orchestral Starting Points (0.4.0+)" in source
    assert "Chamber Orchestra (0.6.0+)" in source


def test_preset_guide_and_links():
    assert '](PRESETS.md)' in (PACKAGE / 'README.md').read_text(encoding='utf-8')
    assert '/jsfx/stagepan/PRESETS.md' in (PACKAGE / 'stagepan.jsfx').read_text(encoding='utf-8')
    text = (PACKAGE / 'PRESETS.md').read_text(encoding='utf-8')
    for chart in ('placement.svg', 'placement-all.svg', 'placement-chamber.svg'):
        assert f']({chart})' in text and (PACKAGE / chart).is_file()
    for required in (
        "104 Modern presets",
        "## Choosing a preset",
        "## Three libraries, three workflows",
        "### Chamber Orchestra",
        "### Ensembles",
        "### Upgrading from 0.6.2",
        "### Recovering a missing library",
        "Ensembles - Strings - High Strings",
        "Ensembles - Strings - Low Strings",
        "Ensembles - Strings - All Strings",
        "stagepan.jsfx.rpl",
        "142 factory presets",
        "Effects/solyarisoftware reaper/jsfx/stagepan/presets/",
        "Import preset library (.rpl)",
        "Export preset library (.rpl)",
        "Download raw file",
        "one shared StagePan preset list",
        "not your native user-preset `.ini`",
        "Modern - Strings - Violins I",
        "Chamber - Strings - Violins I",
    ):
        assert required in text
    links = re.findall(r'\]\((https://raw\.githubusercontent\.com/solyarisoftware/reaper/master/jsfx/stagepan/presets/[^)]+)\)', text)
    assert len(links) == 3
    assert {urlparse(link).path.rsplit("/", 1)[1] for link in links} == {MODERN, CHAMBER, ENSEMBLES}
    for link in links:
        assert (PACKAGE / "presets" / urlparse(link).path.rsplit("/", 1)[1]).is_file()


def test_reference_placements_and_instrument_group_membership():
    all_states = {name.removeprefix("Modern - "): (left, right) for name, left, right in states(MODERN, "Modern")}
    assert all_states["Strings - Violins I"] == (-90, -20)
    assert all_states["Strings - Cellos"] == (15, 75)
    assert all_states["Keys - Organ"] == (-100, 100)
    ensembles = {name.removeprefix('Ensembles - ') for name, _, _ in states(ENSEMBLES, 'Ensembles')}
    for group in ("Strings", "Woodwinds", "Brass"):
        for label in ("High", "Low", "All"):
            assert f"{group} - {label} {group}" in ensembles
    assert sum(" - Featured " in name for name in all_states) == 10
    assert not any(name.startswith(("Other - ", "Soloists - ")) for name in all_states)
