"""Check the concept illustrations and their README references."""
from pathlib import Path
from xml.etree import ElementTree


FOLDER = Path(__file__).resolve().parents[2] / 'stagepan'


def test_current_layout_and_gestures():
    readme = (FOLDER / 'README.md').read_text(encoding='utf-8')
    for name in ('stagepan.svg', 'gestures.svg'):
        assert f']({name})' in readme
        svg = ElementTree.parse(FOLDER / name).getroot()
        assert svg.findtext('{*}title') and svg.findtext('{*}desc')


def test_concept_diagrams():
    readme = (FOLDER / 'README.md').read_text(encoding='utf-8')
    concepts = readme.split('## Possible directions\n', 1)[1].split('## Feedback', 1)[0]
    names = ('orchestral-spans.svg', 'energy-overlay.svg', 'source-analysis.svg', 'shared-stage.svg')
    ns = '{http://www.w3.org/2000/svg}'
    for number, name in enumerate(names, 1):
        section = concepts.split(f'### {number} · ', 1)[1].split('\n### ', 1)[0]
        assert f']({name})' in section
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
