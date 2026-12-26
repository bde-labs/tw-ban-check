import tempfile
import unittest
from pathlib import Path

from tw_ban_check.hygiene import scan

ROOT = Path(__file__).resolve().parent.parent


class HygieneTests(unittest.TestCase):
    def test_project_tree_is_clean(self):
        self.assertIsNone(scan(ROOT))

    def test_git_directory_nul_is_ignored(self):
        with tempfile.TemporaryDirectory(dir=ROOT) as tmp:
            root = Path(tmp)
            git_dir = root / ".git"
            git_dir.mkdir()
            (git_dir / "index").write_bytes(b"DIRC\0")
            (root / "README.md").write_text("ok\n", encoding="utf-8")
            self.assertIsNone(scan(root))

    def test_git_symlink_is_rejected(self):
        with tempfile.TemporaryDirectory(dir=ROOT) as tmp:
            root = Path(tmp)
            target = root / "elsewhere"
            target.mkdir()
            (target / "index").write_bytes(b"\0")
            (root / ".git").symlink_to(target, target_is_directory=True)
            (root / "README.md").write_text("ok\n", encoding="utf-8")
            self.assertEqual(scan(root), "symlink")

    def test_project_file_nul_is_rejected(self):
        with tempfile.TemporaryDirectory(dir=ROOT) as tmp:
            root = Path(tmp)
            (root / "bad.txt").write_bytes(b"a\0b")
            self.assertEqual(scan(root), "nul")
