"""Check schema 2 and the complete generated release, not just sample presets."""

import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / 'tools/placement'))
try:
    import generate_stagepan as generator
    import draw_layout
finally:
    sys.path.pop(0)


class PlacementTests(unittest.TestCase):
    def test_release(self):
        shipped = {p.name: p.read_bytes() for p in generator.SHIPPED.glob('*.RPL')}
        self.assertEqual(generator.libraries(), shipped)

    def test_charts(self):
        for overview, filename in [(True, 'placement.svg'), (False, 'placement-all.svg')]:
            chart = (draw_layout.OUT / filename).read_text(encoding='utf-8')
            self.assertEqual(chart, draw_layout.draw(overview))
            self.assertEqual(chart.count('<circle '), len(draw_layout.FOCUS) if overview else 113)

    def test_duplicate_keys(self):
        with self.assertRaises(ValueError):
            generator.yaml.load('center: 0\ncenter: 1', Loader=generator.Loader)

    def test_invalid_span_or_membership(self):
        for field, value in [('center', -90), ('half_width', True), ('half_width', float('nan')),
                             ('members', ['missing', 'cellos-section']), ('center', 0)]:
            with self.subTest(field=field, value=value):
                text = (generator.SOURCE / 'strings.yaml').read_text(encoding='utf-8')
                data = generator.yaml.load(text, Loader=generator.Loader)
                row = next(r for r in data['entries'] if r['id'] == 'full-strings')
                if field == 'members':
                    row[field] = value
                else:
                    row['stereo'][field] = value
                with self.assertRaises(ValueError):
                    list(generator.validate('strings', data, set(), set()))
