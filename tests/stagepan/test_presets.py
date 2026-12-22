"""Check shipped RPL structure, package declarations and download instructions."""

import base64
import math
from pathlib import Path
import re
import shlex
from urllib.parse import urlparse

PACKAGE = Path(__file__).resolve().parents[2] / "jsfx" / "stagepan"
EXPECTED = {"Strings": 25, "Woodwinds": 25, "Brass": 20, "Percussion": 21, "Keys": 6, "Plucked": 7, "Choir": 9}
BANK = "StagePan-Orchestra-Modern.RPL"
FX_LABEL = 'JS: StagePan [solyarisoftware reaper/jsfx/stagepan/stagepan.jsfx]'


def states():
    text = (PACKAGE / "presets" / BANK).read_text(encoding="ascii")
    assert text.splitlines()[0] == f'<REAPER_PRESET_LIBRARY "{FX_LABEL}"'
    matches = re.findall(r'<PRESET `([^`\n]+)`\s+([A-Za-z0-9+/=\s]+?)\s*>', text)
    result = []
    for name, encoded in matches:
        payload = base64.b64decode("".join(encoded.split()), validate=True).decode("ascii")
        tokens = shlex.split(payload)
        assert len(tokens) == 65
        assert tokens[2:64] == ["-"] * 62
        assert tokens[64] == name
        assert name.startswith("Modern - ")
        left, right = float(tokens[0]), float(tokens[1])
        assert math.isfinite(left) and math.isfinite(right)
        assert -100 <= left <= right <= 100
        result.append((name, left, right))
    return result


def test_modern_library_has_113_valid_unique_presets():
    folder = PACKAGE / "presets"
    assert {path.name for path in folder.glob("*.RPL")} == {BANK}
    all_states = states()
    assert [name.split(" - ")[1] for name, _, _ in all_states] == [
        group for group, count in EXPECTED.items() for _ in range(count)
    ]
    assert len(all_states) == 113
    assert len({name for name, _, _ in all_states}) == 113


def test_package_provides_effect_assets_without_factory_auto_import():
    source = (PACKAGE / "stagepan.jsfx").read_text(encoding="utf-8")
    provides = source.split("// @provides\n", 1)[1].split("// @about", 1)[0]
    assert provides.strip() == f"//   [effect] presets/{BANK}"
    assert "@metapackage" not in source
    assert not any(path.name.lower().endswith(".jsfx.rpl") for path in (PACKAGE / "presets").iterdir())
    # @about is package-wide, including old releases: availability must be explicit.
    assert "Orchestral Starting Points (0.4.0+)" in source


def test_preset_guide_and_links():
    assert '](PRESETS.md)' in (PACKAGE / 'README.md').read_text(encoding='utf-8')
    assert '/jsfx/stagepan/PRESETS.md' in (PACKAGE / 'stagepan.jsfx').read_text(encoding='utf-8')
    text = (PACKAGE / 'PRESETS.md').read_text(encoding='utf-8')
    for chart in ('placement.svg', 'placement-all.svg'):
        assert f']({chart})' in text and (PACKAGE / chart).is_file()
    for required in (
        "113 optional placement presets in one library",
        "available from **0.4.0**",
        "Synchronization downloads the preset library.",
        "It does not import it into REAPER's native preset list.",
        "Effects/solyarisoftware reaper/jsfx/stagepan/presets/",
        "Import preset library (.rpl)",
        "Export preset library (.rpl)",
        "Download raw file",
        "one shared StagePan preset list",
        "not your native user-preset `.ini`",
        "Modern - Strings - Violins I",
    ):
        assert required in text
    links = re.findall(r'\]\((https://raw\.githubusercontent\.com/solyarisoftware/reaper/master/jsfx/stagepan/presets/[^)]+)\)', text)
    assert len(links) == 1
    assert {urlparse(link).path.rsplit("/", 1)[1] for link in links} == {BANK}
    for link in links:
        assert (PACKAGE / "presets" / urlparse(link).path.rsplit("/", 1)[1]).is_file()


def test_reference_placements_and_instrument_group_membership():
    all_states = {name.removeprefix("Modern - "): (left, right) for name, left, right in states()}
    assert all_states["Strings - Violins I"] == (-90, -20)
    assert all_states["Strings - Cellos"] == (15, 75)
    assert all_states["Keys - Organ"] == (-100, 100)
    for group in ("Strings", "Woodwinds", "Brass"):
        for label in ("High", "Low", "All"):
            assert f"{group} - {label} {group}" in all_states
    assert sum(" - Featured " in name for name in all_states) == 10
    assert not any(name.startswith(("Other - ", "Soloists - ")) for name in all_states)
