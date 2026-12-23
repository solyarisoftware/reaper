"""Static source checks only; REAPER remains the compiler."""
import unittest
from pathlib import Path

SOURCE = (Path(__file__).resolve().parents[2] / 'jsfx/stagepan/stagepan.jsfx').read_text()


class Header(unittest.TestCase):
    def test_identity(self):
        self.assertEqual(SOURCE.splitlines()[0], 'desc:StagePan')
        self.assertIn('// @description StagePan', SOURCE.splitlines())
        version = SOURCE.split('// @version ')[1].splitlines()[0]
        self.assertIn(f'\nversion: {version}\n', SOURCE)
        self.assertIn(f'"v{version}"', SOURCE)
        changelog = (Path(__file__).resolve().parents[2] / 'jsfx/stagepan/CHANGELOG.md').read_text()
        self.assertIn(f'## {version}', changelog)
        self.assertIn(SOURCE.split('// @changelog\n//   ')[1].splitlines()[0], changelog)
        for text in ('NORMAL STEREO', 'REVERSED STEREO', 'CENTERED MONO', 'OFF-CENTER MONO',
                     'NORMAL', 'MONO', 'REVERSED', 'CENTERED', 'RESET'):
            self.assertIn(f'"{text}"', SOURCE)
        self.assertNotIn('"StagePan"', SOURCE.split('@gfx')[-1])
        self.assertNotIn('"Reset"', SOURCE)
        self.assertNotIn('free_edit', SOURCE)

    def test_routing(self):
        for kind in ('in_pin:', 'out_pin:'):
            self.assertEqual([s for s in SOURCE.splitlines() if s.startswith(kind)],
                             [kind+'Left', kind+'Right'])

    def test_endpoints(self):
        self.assertIn('slider1:-100<-100,100,0>', SOURCE)
        self.assertIn('slider2:100<-100,100,0>', SOURCE)

    def test_sections(self):
        self.assertEqual([s.split()[0] for s in SOURCE.splitlines() if s.startswith('@')],
                         ['@serialize', '@init', '@sample', '@gfx'])
        self.assertNotIn('file_', SOURCE.split('@serialize')[1].split('@init')[0])
        self.assertEqual(len([s for s in SOURCE.splitlines() if s.startswith('slider') and ':' in s]), 2)


if __name__ == '__main__':
    unittest.main()
