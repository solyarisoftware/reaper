"""Guard the explicit JSFX package migration and its user-facing entry points."""
from pathlib import Path
import re
import unittest

ROOT = Path(__file__).resolve().parents[1]
PLUGINS = ('stagepan', 'bloomscope', 'ccscope', 'polytrills')


class JsfxLayoutTests(unittest.TestCase):
    def test_plugins_live_under_jsfx_without_legacy_aliases(self):
        for name in PLUGINS:
            folder = ROOT / 'jsfx' / name
            self.assertTrue(folder.is_dir(), name)
            self.assertFalse(folder.is_symlink(), name)
            self.assertFalse((ROOT / name).exists(), name)
            main = (folder / f'{name}.jsfx').read_text()
            self.assertTrue(main.startswith('desc:'), name)
            self.assertRegex(main, r'(?m)^// @version \S+$')
            for include in re.findall(r'(?m)^import (\S+)$', main):
                self.assertTrue((folder / include).is_file(), include)

    def test_reapack_scans_packages_but_not_the_developer_corpus(self):
        config = (ROOT / '.reapack-index.conf').read_text()
        ignored = {line.split(maxsplit=1)[1].rstrip('/') for line in config.splitlines()
                   if line.startswith('--ignore ')}
        self.assertNotIn('jsfx', ignored)
        self.assertNotIn('reascripts', ignored)
        self.assertIn('jsfx/polytrills/corpus', ignored)

    def test_migration_is_explicit_in_every_package(self):
        guide = 'docs/jsfx-package-migration.md'
        self.assertTrue((ROOT / guide).is_file())
        self.assertIn(guide, (ROOT / 'README.md').read_text())
        for name in PLUGINS:
            package = ROOT / 'jsfx' / name
            self.assertIn('../../' + guide, (package / 'README.md').read_text())
            self.assertIn('/' + guide, (package / f'{name}.jsfx').read_text())
            self.assertIn(f'`jsfx/{name}/{name}.jsfx`', (ROOT / guide).read_text())

    def test_migration_guide_has_a_default_and_all_sync_outcomes(self):
        guide = (ROOT / 'docs/jsfx-package-migration.md').read_text()
        self.assertIn('## Recommended: clean reinstall', guide)
        self.assertIn('## Alternative: gradual migration', guide)
        self.assertIn('Install new packages when synchronizing', guide)
        self.assertIn('Prompt to uninstall obsolete packages', guide)
        self.assertIn('FX → Scan for new plugins (F5)', guide)
        self.assertIn('do not rely on Replace FX to copy them', guide)
        for setting in ('Off', 'On'):
            for choice in ('Keep', 'Remove'):
                self.assertIn(f'| {setting} | {choice} |', guide)
        readme = (ROOT / 'README.md').read_text()
        self.assertIn('docs/jsfx-package-migration.md#recommended-clean-reinstall', readme)
        self.assertIn('docs/jsfx-package-migration.md#what-if-you-only-synchronize', readme)

    def test_root_catalogue_links_target_the_relocated_plugins(self):
        readme = (ROOT / 'README.md').read_text()
        for name in PLUGINS:
            self.assertIn(f'(jsfx/{name}/README.md)', readme)
        self.assertIn('<summary>Use JSFX outside REAPER (optional)</summary>', readme)
        self.assertTrue((ROOT / 'reascripts/README.md').is_file())


if __name__ == '__main__':
    unittest.main()
