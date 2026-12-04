import unittest
from pathlib import Path
from tempfile import TemporaryDirectory

from drill import capture, verify


class RestoreTests(unittest.TestCase):
    def setUp(self):
        temp = TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        base = Path(temp.name)
        self.root = base / "source"
        self.root.mkdir()
        self.manifest = base / "snapshot.json"
        (self.root / "item").write_bytes(b"track")
        capture(self.root, self.manifest)

    def test_clean_and_same_size_change(self):
        self.assertEqual(verify(self.root, self.manifest), [])
        (self.root / "item").write_bytes(b"crack")
        self.assertEqual(verify(self.root, self.manifest), [("changed", "item")])

    def test_renamed_file(self):
        (self.root / "item").rename(self.root / "other")
        self.assertEqual(verify(self.root, self.manifest), [("missing", "item"), ("unexpected", "other")])

    def test_manifest_outside_root(self):
        with self.assertRaises(ValueError):
            capture(self.root, self.root / "manifest")

    def test_missing_restore_cannot_pass(self):
        with self.assertRaises(ValueError):
            verify(self.root / "absent", self.manifest)
