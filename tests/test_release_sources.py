"""Release checks that run with just the Python standard library."""

import json
import shutil
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from scripts import build_brxt, version


class ReleaseSources(unittest.TestCase):
    def test_symbolic_link_in_source_directory_is_refused_before_import(self):
        with tempfile.TemporaryDirectory() as tmp:
            base = Path(tmp)
            root = base / "worktree"
            root.mkdir()
            outside = base / "standalone-source"
            outside.mkdir()
            for filename in build_brxt.REQUIRED_FILES:
                shutil.copyfile(ROOT / filename, root / filename)
            (root / "src").mkdir()
            (root / "src/zoteroagent").symlink_to(outside, target_is_directory=True)
            with self.assertRaisesRegex(build_brxt.Refused, r"src/zoteroagent is a symbolic link"):
                build_brxt.check(root, count_tools=False)

    def test_symbolic_link_in_skill_parent_is_refused(self):
        with tempfile.TemporaryDirectory() as tmp:
            base = Path(tmp)
            root = base / "worktree"
            outside = base / "standalone-skill"
            outside.mkdir()
            (outside / "SKILL.md").write_text("Example skill\n", encoding="utf-8")
            (root / "skills").mkdir(parents=True)
            (root / "skills/zotero-citation-library").symlink_to(outside, target_is_directory=True)
            with self.assertRaisesRegex(build_brxt.Refused, r"skills/zotero-citation-library is a symbolic link"):
                build_brxt._check_source_path(root, root / "skills/zotero-citation-library/SKILL.md")

    def test_missing_version_marker_leaves_all_inputs_unchanged(self):
        files = {
            "manifest.json": json.dumps({"name": "zoteroagent", "version": "0.2.1"}),
            "pyproject.toml": '[project]\nversion = "0.2.1"\n',
            "src/zoteroagent/__init__.py": '__version__ = "0.2.1"\n',
            "README.md": "# Zotero Library\n",
        }
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            (root / "src/zoteroagent").mkdir(parents=True)
            for filename, value in files.items():
                (root / filename).write_text(value, encoding="utf-8")
            with self.assertRaisesRegex(SystemExit, r"README.md has no version line"):
                version.bump(root, "0.3.0")
            for filename, value in files.items():
                self.assertEqual((root / filename).read_text(encoding="utf-8"), value)

    def test_version_refuses_manifest_outside_repository(self):
        with tempfile.TemporaryDirectory() as tmp:
            base = Path(tmp)
            outside = base / "extension-manifest.json"
            outside.write_text(json.dumps({"name": "zoteroagent", "version": "0.2.1"}), encoding="utf-8")
            root = base / "worktree"
            root.mkdir()
            (root / "manifest.json").symlink_to(outside)
            with self.assertRaisesRegex(SystemExit, r"manifest.json resolves outside the repository"):
                version.bump(root, "0.3.0")
