"""Check schema 2 and the complete generated release, not just sample presets."""

import subprocess
import sys
import tempfile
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
        factory = generator.SHIPPED.parent / 'stagepan.jsfx.rpl'
        shipped[factory.name] = factory.read_bytes()
        self.assertEqual(generator.libraries(), shipped)

    def test_custom_catalog_exports_selected_groups_in_order(self):
        with tempfile.TemporaryDirectory() as temp_dir:
            root = Path(temp_dir)
            custom = root / 'small-orchestra'
            custom.mkdir()
            for group in ('plucked', 'strings'):
                data = generator.yaml.safe_load((generator.SOURCE / f'{group}.yaml').read_text(encoding='utf-8'))
                data['layout'] = custom.name
                data['entries'] = data['entries'][:1]
                (custom / f'{group}.yaml').write_text(generator.yaml.safe_dump(data), encoding='utf-8')
            output = root / 'review'
            cmd = [sys.executable, generator.__file__, '--catalog', str(custom),
                   '--prefix', 'Small Orchestra', '--output', str(output)]
            subprocess.run(cmd, check=True, capture_output=True)
            bank = output / 'StagePan-Orchestra-Small-Orchestra.RPL'
            self.assertEqual(list(output.iterdir()), [bank])
            self.assertEqual(bank.read_bytes(), generator.render([
                ('Small Orchestra - Strings - Violins I', (-90, -20)),
                ('Small Orchestra - Plucked - Harp 1', (-80, -50)),
            ]))
            self.assertNotEqual(subprocess.run(cmd, capture_output=True).returncode, 0)
            svg = draw_layout.draw_catalog(custom, 'Small Orchestra')
            self.assertEqual(svg.count('<circle '), 2)
            self.assertLess(svg.index('Violins I'), svg.index('Harp 1'))
            self.assertIn('>-90 / -20</text>', svg)
            self.assertIn('>-80 / -50</text>', svg)

    def test_charts(self):
        for overview, filename in [(True, 'placement.svg'), (False, 'placement-all.svg')]:
            chart = (draw_layout.OUT / filename).read_text(encoding='utf-8')
            self.assertEqual(chart, draw_layout.draw(overview))
            self.assertEqual(chart.count('<circle '), len(draw_layout.FOCUS) if overview else 113)
        chamber = (draw_layout.OUT / 'placement-chamber.svg').read_text(encoding='utf-8')
        self.assertEqual(chamber, draw_layout.draw_catalog(generator.CHAMBER_SOURCE, 'Chamber'))
        self.assertEqual(chamber.count('<circle '), 15)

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
