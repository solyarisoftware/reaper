"""Public product identity, package wiring and ALPHA contract checks."""
from pathlib import Path
import re
import shutil
import tempfile
import unittest

from lint_header import check

ROOT = Path(__file__).resolve().parents[2]
PACKAGE = ROOT / 'bloomscope'
TESTS = Path(__file__).resolve().parent
TAGLINE = "See how your instrument's sound unfolds in relation to MIDI notes."


class IdentityTests(unittest.TestCase):
    def test_public_name_tagline_and_versions_are_consistent(self):
        main = (PACKAGE / 'bloomscope.jsfx').read_text()
        self.assertEqual(main.splitlines()[0], 'desc:BloomScope')
        self.assertIn('// @description BloomScope\n', main)
        version = re.search(r'^// @version (\S+)$', main, re.MULTILINE).group(1)
        self.assertRegex(version, r'^0\.[01]\.\d+$')
        self.assertIn('//   ' + TAGLINE, main)
        layout = (PACKAGE / 'bloomscope_layout.jsfx-inc').read_text()
        self.assertIn('BLOOMSCOPE_VERSION = "' + version + '";', layout)
        self.assertIn(TAGLINE, (PACKAGE / 'README.md').read_text())
        self.assertIn('## ' + version + ' ', (PACKAGE / 'CHANGELOG.md').read_text())

    def test_alpha_warning_badge_and_changelog_match_metadata(self):
        main = (PACKAGE / 'bloomscope.jsfx').read_text()
        readme = (PACKAGE / 'README.md').read_text()
        self.assertIn('> [!WARNING]\n> **ALPHA**', readme)
        self.assertIn('**ALPHA**', main)
        self.assertRegex((ROOT / 'README.md').read_text(),
                         r'(?m)^\| \[BloomScope\].*status-ALPHA-yellow')
        version = re.search(r'^// @version (\S+)$', main, re.MULTILINE).group(1)
        changes = re.search(r'^// @changelog\n((?://   .*\n)+)', main, re.MULTILINE).group(1)
        changes = [line.removeprefix('//   ').strip() for line in changes.splitlines()]
        section = (PACKAGE / 'CHANGELOG.md').read_text().split('## ' + version + ' ', 1)[1].split('\n## ', 1)[0]
        documented = [re.sub(r'\s*\(https?://[^\s)]+\)', '', line[2:]).strip()
                      for line in section.splitlines() if line.startswith('- ')]
        self.assertEqual(changes, documented)

    def test_description_covers_combined_audio_and_optional_midi(self):
        main = (PACKAGE / 'bloomscope.jsfx').read_text()
        for phrase in ('combined audio output', 'Chords, ensembles, overlapping notes and release tails',
                       'not a separate envelope for each MIDI note', 'not a sum of per-note envelopes',
                       'MIDI input is optional', 'not while stopped, paused or recording',
                       'Use project playrate 1', 'A detected transport jump starts a new capture segment',
                       'confirmed earlier results stay', 'not exact in-block positions',
                       'optional Repeat sync helper'):
            self.assertIn(phrase, main)

    def test_readme_explains_polyphony_and_capture_limits(self):
        readme=' '.join((PACKAGE/'README.md').read_text().lower().split())
        for phrase in ('combined audio at its fx-chain position','it does not separate voices',
                       'without midi','not pedal-up','capture runs while **playing**','playrate 1',
                       'baseline unverified','onset latency','release time'):
            self.assertIn(phrase,readme)

    def test_six_current_real_examples_replace_legacy_screenshots(self):
        import struct
        readme=(PACKAGE/'README.md').read_text()
        self.assertNotIn('github.com/user-attachments/assets/',readme)
        self.assertNotIn('images/bloomscope-019-',readme)
        images=re.findall(r'!\[[^\]]*\]\((images/bloomscope-0112-[^)]+)\)',readme)
        cases=('overview','isolated','overlap','release','split','repeat')
        self.assertEqual(set(images),{f'images/bloomscope-0112-{case}.png' for case in cases})
        self.assertEqual(len(images),6)
        normalized=' '.join(readme.split())
        self.assertIn('real instrument/MIDI project',normalized)
        self.assertIn('No curve, timestamp or numeric label was repainted',normalized)
        self.assertIn('crop enlarged 2× for readability',normalized)
        for image in images:
            raw=(PACKAGE/image).read_bytes()
            self.assertEqual(raw[:8],b'\x89PNG\r\n\x1a\n')
            size=(750,468) if image.endswith('-overlap.png') else (1280,720)
            self.assertEqual(struct.unpack('>II',raw[16:24]),size)

    def test_product_page_links_open_calculation_reference(self):
        readme = (PACKAGE / 'README.md').read_text()
        reference = (PACKAGE / 'docs' / 'measurement-reference.md').read_text()
        self.assertIn('(docs/measurement-reference.md)', readme)
        self.assertIn('(../README.md)', reference)
        for text in (readme, reference):
            self.assertNotRegex(text, r'(?i)</?(?:details|summary)\b')
        self.assertIn('floor(value_ms + 0.5)', reference)
        self.assertIn('(v[n/2−1] + v[n/2]) / 2', reference)
        for heading in ('## Timing formulas and validity rules',
                        '## Amplitude and display calculations',
                        '## Onset, Quiet and baseline',
                        '## Batch calculations and observation limits'):
            self.assertIn(heading, reference)

    def test_readme_introduces_workflow_before_metrics_and_layout(self):
        readme = (PACKAGE / 'README.md').read_text()
        headings = ('## Why BloomScope exists', '## Make a first measurement',
                    '## Start with the Gesture', '## Measure how the sound unfolds',
                    '## Find your way around the interface', '## Six real examples')
        positions = [readme.index(heading) for heading in headings]
        self.assertEqual(positions, sorted(positions))
        normalized = ' '.join(readme.split())
        for phrase in ('occasional measurement tool', 'one articulation per comparison track',
                       'not articulation recognition', 'not a room RT60',
                       'not a diagnosis of disk/RAM streaming'):
            self.assertIn(phrase, normalized)
        for panel in ('### 1. Control panel', '### 2. Audio plot area',
                      '### 3. Timing panel', '### 4. MIDI strip', '### 5. Status bar'):
            self.assertIn(panel, readme)

    def test_readme_separates_current_release_from_requested_behavior(self):
        readme = (PACKAGE / 'README.md').read_text()
        normalized = ' '.join(readme.split())
        for phrase in ('### 1. Control panel', '| **DETECT** |',
                       'Independent strip visibility is not yet a released option',
                       'without an automatic Clear', 'does not change Freeze or reset the calibration batch',
                       'not the target state of every open CR', 'not released features'):
            self.assertIn(phrase, normalized)
        for number in (38, 40, 41, 42, 43, 44, 45):
            self.assertIn(f'https://github.com/solyarisoftware/reaper/issues/{number}', readme)

    def test_documentation_has_parallel_horizontal_streams_and_formulas(self):
        readme = (PACKAGE / 'README.md').read_text()
        reference = (PACKAGE / 'docs' / 'measurement-reference.md').read_text()
        diagrams = re.findall(r'```mermaid\n(.*?)```', readme + '\n' + reference, re.S)
        self.assertEqual(len(diagrams), 2)
        self.assertTrue(all('flowchart LR' in d for d in diagrams))
        self.assertIn('MIDI', diagrams[0]); self.assertIn('Stereo', diagrams[0])
        for formula in ('t_onset − t_on', 't_quiet − t_off',
                        't_first − t_onset', 't_quiet − t_onset'):
            self.assertIn(formula, readme)
            self.assertIn(formula, reference)
        self.assertIn('Marker height is not measured peak amplitude', readme)

    def test_namespace_is_shared_by_plugin_action_and_host_probe(self):
        namespace = 'BloomScope_Loop_v1'
        main = (PACKAGE / 'bloomscope.jsfx').read_text()
        action = (PACKAGE / 'bloomscope_loop_companion.lua').read_text()
        probe = (TESTS / 'build_loop_host_probe.py').read_text()
        self.assertIn('options:gmem=' + namespace, main)
        self.assertIn("'" + namespace + "'", action)
        self.assertIn(namespace, probe)

    def test_package_wiring_and_action_registration(self):
        self.assertEqual(check(), [])
        self.assertEqual(len(list(PACKAGE.glob('*.jsfx*'))), 14)
        self.assertIn('-- @noindex\n', (PACKAGE / 'bloomscope_loop_companion.lua').read_text())

    def test_linter_rejects_a_missing_include_and_wrong_action_type(self):
        with tempfile.TemporaryDirectory() as directory:
            package = Path(directory) / 'bloomscope'
            shutil.copytree(PACKAGE, package)
            (package / 'bloomscope_midi.jsfx-inc').unlink()
            main = package / 'bloomscope.jsfx'
            main.write_text(main.read_text().replace('[script main=main]', '[main]'))
            errors = check(package)
            self.assertTrue(any('missing or unowned include' in error for error in errors))
            self.assertIn('companion must be provided as a Main script', errors)

    def test_runtime_sources_have_no_old_brand_or_private_source_dependencies(self):
        previous_names = ('env' + 'scope', 'envelope' + 'scope', 'response' + 'scope')
        for path in PACKAGE.iterdir():
            if path.suffix not in ('.jsfx', '.jsfx-inc', '.lua'):
                continue
            text = path.read_text().lower()
            for previous in previous_names:
                with self.subTest(filename=path.name, previous=previous):
                    self.assertNotIn(previous, path.name.lower())
                    self.assertNotIn(previous, text)
            self.assertNotIn('jsfx-lab/', text)
            self.assertNotIn('reamate/scores', text)


if __name__ == '__main__':
    unittest.main(verbosity=2)
