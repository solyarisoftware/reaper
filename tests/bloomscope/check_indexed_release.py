#!/usr/bin/env python3
"""Check indexed BloomScope runtime sources, allowing package-wide metadata edits."""
from pathlib import Path
import re
import subprocess
import sys
import xml.etree.ElementTree as ET

ROOT = Path(__file__).resolve().parents[2]
PACKAGE = ROOT / "jsfx" / "bloomscope"


def git_blob(commit, filename):
    return subprocess.check_output(["git", "-C", str(ROOT), "show", f"{commit}:jsfx/bloomscope/{filename}"])


def runtime_bytes(filename, data):
    # ReaPack intentionally updates @about/@link without changing a version.
    # Compare the effect identity and runtime, not that package-wide header.
    if filename == "bloomscope.jsfx" and b"options:no_meter" in data:
        return data.split(b"\n", 1)[0] + b"\n" + data.split(b"options:no_meter", 1)[1]
    return data


def check(package=PACKAGE, index_path=ROOT / "index.xml", blob_loader=git_blob):
    main = (package / "bloomscope.jsfx").read_text()
    version = re.search(r"^// @version (\S+)$", main, re.MULTILINE).group(1)
    expected = set(re.findall(r"^import (\S+)$", main, re.MULTILINE))
    expected.add("bloomscope.jsfx")
    expected.update(re.findall(r"^//   \[script main=main\] (\S+)$", main, re.MULTILINE))
    root = ET.parse(index_path).getroot()
    item = root.find("./category[@name='jsfx/bloomscope']/reapack[@name='bloomscope.jsfx']")
    release = item.find(f"./version[@name='{version}']") if item is not None else None
    if release is None:
        return [f"BloomScope {version} is missing from the generated index"]
    sources = release.findall("source")
    indexed = [s.get("file", "bloomscope.jsfx") for s in sources]
    errors = []
    if set(indexed) != expected or len(indexed) != len(expected):
        errors.append(f"BloomScope {version}: indexed file set differs from the current package")
    for source, filename in zip(sources, indexed):
        if filename not in expected:
            continue
        match = re.fullmatch(
            r"https://github\.com/solyarisoftware/reaper/raw/([0-9a-f]{40})/jsfx/bloomscope/(.+)",
            source.text or "")
        if not match or match.group(2) != filename:
            errors.append(f"Invalid pinned source URL: {filename}")
            continue
        try:
            data = blob_loader(match.group(1), filename)
        except subprocess.CalledProcessError:
            errors.append(f"Cannot read indexed Git source: {filename}")
            continue
        if runtime_bytes(filename, data) != runtime_bytes(filename, (package / filename).read_bytes()):
            # Name the pinned commit: a mismatch is either a stale pin or a stale
            # package, and the sha is what tells the two apart.
            errors.append(f"Indexed source differs from current package: {filename}"
                          f" (pinned at {match.group(1)[:10]})")
    return errors


if __name__ == "__main__":
    failures = check()
    for failure in failures:
        print("ERROR:", failure, file=sys.stderr)
    print(f"BloomScope indexed release: {len(failures)} error(s)")
    raise SystemExit(bool(failures))
