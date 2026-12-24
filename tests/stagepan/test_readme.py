"""Check the concept illustrations and their README references."""
from pathlib import Path
from xml.etree import ElementTree


FOLDER = Path(__file__).resolve().parents[2] / 'jsfx' / 'stagepan'


def test_current_layout_and_gestures():
    readme = (FOLDER / 'README.md').read_text(encoding='utf-8')
    using = (FOLDER / 'USING.md').read_text(encoding='utf-8')
    assert '](stagepan.svg)' in readme and '](gestures.svg)' in using
    for name in ('stagepan.svg', 'gestures.svg'):
        svg = ElementTree.parse(FOLDER / name).getroot()
        assert svg.findtext('{*}title') and svg.findtext('{*}desc')


def test_using_page_images():
    using = (FOLDER / 'USING.md').read_text(encoding='utf-8')
    for name in ('using-arc.png', 'using-linear.png', 'using-menu.png', 'using-reverse.png'):
        assert f']({name})' in using and (FOLDER / name).is_file()


def test_concept_diagrams():
    readme = (FOLDER / 'README.md').read_text(encoding='utf-8')
    examples = readme.split('## Musical examples\n')[1].split('\n## ')[0]
    assert '](PRESETS.md#stereo-charts)' in examples
    assert '](orchestral-spans.svg)' not in readme
    assert '## Stereo charts' in (FOLDER / 'PRESETS.md').read_text(encoding='utf-8')
    version = (FOLDER / 'stagepan.jsfx').read_text().split('// @version ')[1].splitlines()[0]
    assert f'>v{version}</text>' in (FOLDER / 'stagepan.svg').read_text()
    assert '](TECHNICAL.md)' in readme and (FOLDER / 'TECHNICAL.md').is_file()
    names = ('orchestral-spans.svg', 'energy-overlay.svg', 'stage-distance.svg', 'shared-stage.svg')
    ns = '{http://www.w3.org/2000/svg}'
    for number, name in enumerate(names, 50):
        assert f'](https://github.com/solyarisoftware/reaper/discussions/{number})' in readme
        svg = ElementTree.parse(FOLDER / name).getroot()
        assert svg.tag == ns + 'svg'
        assert svg.find(ns + 'rect') is not None
        assert svg.findtext(ns + 'title') and svg.findtext(ns + 'desc')


def test_text_diagram_borders():
    readme = (FOLDER / 'README.md').read_text(encoding='utf-8')
    for diagram in readme.split('```')[1::2]:
        rows = diagram.splitlines()[1:]
        if rows and rows[0].startswith('┌'):
            assert rows[0].endswith('┐') and rows[-1].endswith('┘')
            assert all(row.startswith('│') and row.endswith('│') for row in rows[1:-1])
            assert all('\t' not in row and len(row) == len(rows[0]) for row in rows)
