"""Generated-index guard against stale pins and omitted runtime includes."""
from pathlib import Path
import re
import tempfile
import unittest
import xml.etree.ElementTree as ET

from check_indexed_release import check

PACKAGE = Path(__file__).resolve().parents[2] / "jsfx" / "bloomscope"
COMMIT = "a" * 40


class IndexedReleaseTests(unittest.TestCase):
    def run_check(self, missing=None, extra=None, wrong=None, metadata_only=False, duplicate=False):
        main = (PACKAGE / "bloomscope.jsfx").read_text()
        version = re.search(r"^// @version (\S+)$", main, re.MULTILINE).group(1)
        names = re.findall(r"^import (\S+)$", main, re.MULTILINE)
        names += ["bloomscope.jsfx"]
        names += re.findall(r"^//   \[script main=main\] (\S+)$", main, re.MULTILINE)
        root = ET.Element("index")
        category = ET.SubElement(root, "category", name="jsfx/bloomscope")
        item = ET.SubElement(category, "reapack", name="bloomscope.jsfx")
        release = ET.SubElement(item, "version", name=version)
        for name in names + ([extra] if extra else []) + ([names[0]] if duplicate else []):
            if name == missing:
                continue
            source = ET.SubElement(release, "source", file=name)
            source.text = f"https://github.com/solyarisoftware/reaper/raw/{COMMIT}/jsfx/bloomscope/{name}"

        def loader(commit, filename):
            self.assertEqual(commit, COMMIT)
            data = (PACKAGE / filename).read_bytes()
            if filename == wrong:
                return b"stale source"
            if filename == "bloomscope.jsfx" and metadata_only:
                return data.replace(b"// @about\n", b"// @about\n//   Revised package description.\n")
            return data

        with tempfile.TemporaryDirectory() as directory:
            index = Path(directory) / "index.xml"
            ET.ElementTree(root).write(index)
            return check(PACKAGE, index, loader)

    def test_complete_matching_source_set_passes(self):
        self.assertEqual(self.run_check(), [])

    def test_missing_velocity_or_palette_is_detected(self):
        for name in ("bloomscope_velocity.jsfx-inc", "bloomscope_palette.jsfx-inc"):
            errors = self.run_check(missing=name)
            self.assertTrue(any("indexed file set differs" in e for e in errors))

    def test_stale_source_bytes_are_detected_even_if_names_match(self):
        for name in ("bloomscope.jsfx", "bloomscope_notes.jsfx-inc", "bloomscope_palette.jsfx-inc"):
            errors = self.run_check(wrong=name)
            self.assertIn("Indexed source differs from current package: " + name + " (pinned at",
                      " ".join(errors))

    def test_package_wide_description_updates_do_not_require_a_new_pin(self):
        self.assertEqual(self.run_check(metadata_only=True), [])

    def test_user_config_is_not_an_installed_runtime_asset(self):
        errors = self.run_check(extra="colors.txt")
        self.assertTrue(any("indexed file set differs" in e for e in errors))

    def test_duplicate_runtime_sources_are_rejected(self):
        errors = self.run_check(duplicate=True)
        self.assertTrue(any("indexed file set differs" in e for e in errors))

    def test_guard_runs_after_index_generation_and_before_push(self):
        workflow = (PACKAGE.parent.parent / ".github/workflows/deploy.yml").read_text()
        self.assertLess(workflow.index("reapack-index --commit"),
                        workflow.index("python3 tests/bloomscope/check_indexed_release.py"))
        self.assertLess(workflow.index("python3 tests/bloomscope/check_indexed_release.py"),
                        workflow.index("run:  git push"))


if __name__ == "__main__":
    unittest.main(verbosity=2)
