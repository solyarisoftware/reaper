"""Keep the vertical borders of the monospace sketches aligned."""
from pathlib import Path


def test_diagram_borders():
    readme = Path(__file__).resolve().parents[2] / 'smartpan/README.md'
    boxes = 0
    for diagram in readme.read_text(encoding='utf-8').split('```')[1::2]:
        rows = diagram.splitlines()[1:]
        if not rows:
            continue
        if rows[0].startswith('┌'):
            boxes += 1
            assert rows[0].endswith('┐') and rows[-1].endswith('┘')
            assert all(row.startswith('│') and row.endswith('│') for row in rows[1:-1])
        elif rows[0].startswith('LEFT '):
            rows = rows[1:]
            assert all(row.startswith((' │', ' ├')) and row.endswith('│') for row in rows)
        else:
            continue
        for row in rows:
            assert '\t' not in row and len(row) == len(rows[0]), row
    assert boxes >= 3
