"""Exercise Quixel ingestion on synthetic files without network or real mounts."""
import json
import sys
import tempfile
import unittest
from argparse import Namespace
from pathlib import Path
from unittest.mock import patch

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "skills/quixel-assets/scripts"))
import quixel as q


class QuixelTest(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.base = Path(tmp.name).resolve()
        self.src = self.base / "asset.glb"
        self.src.write_bytes(b"abc")
        self.root = self.base / "Library" / "models"
        self.root.mkdir(parents=True)
        uid = "00000000-0000-4000-8000-000000000001"
        self.url = "https://www.fab.com/listings/" + uid
        self.a = Namespace(root=self.root, src=self.src, listing=self.url + "?source=test",
                           license="Test", variant="glb-2k", server="test.invalid",
                           share="Library", volume="test", volume_free=2**32,
                           share_free=2**32)
        self.target = self.root / "Quixel-Megascans" / uid / self.a.variant
        self.files = q.scan(self.src)

    @patch.object(q, "guard", return_value=2**32)
    def test_single_file_and_repeat(self, _):
        self.assertEqual(q.ingest(self.a, self.files), "verified new")
        receipt = json.loads((self.target / "receipt.json").read_text())
        self.assertEqual(receipt["source"], self.url)
        self.assertEqual(receipt["files"], self.files)
        self.assertEqual((self.target / "original/asset.glb").read_bytes(), b"abc")
        with patch.object(q.shutil, "copyfile") as copy:
            self.assertEqual(q.ingest(self.a, self.files), "verified existing")
            copy.assert_not_called()

    @patch.object(q, "guard", return_value=2**32)
    def test_conflict_preserves_original(self, _):
        q.ingest(self.a, self.files)
        self.src.write_bytes(b"xyz")
        with self.assertRaises(ValueError):
            q.ingest(self.a, q.scan(self.src))
        self.assertEqual((self.target / "original/asset.glb").read_bytes(), b"abc")

    @patch.object(q, "guard", return_value=2**30 + 5)
    def test_space_includes_reserve_and_second_copy(self, _):
        with self.assertRaisesRegex(ValueError, "Insufficient"):
            q.ingest(self.a, self.files)
        self.assertFalse(list(self.root.iterdir()))

    def test_symlinks_rejected(self):
        alias = self.base / "alias"
        alias.symlink_to(self.src)
        with self.assertRaises(ValueError):
            q.scan(alias)
        (self.root / "Quixel-Megascans").symlink_to(self.base, target_is_directory=True)
        with patch.object(q, "guard", return_value=2**32), self.assertRaises(ValueError):
            q.ingest(self.a, self.files)
        self.assertFalse(self.target.exists())

    def test_wrong_server(self):
        mount = self.root.parent
        listing = f"//other.invalid/Library on {mount} (smbfs, local)"
        with patch.object(q, "Path", return_value=self.base), patch.object(
            Path, "is_mount", return_value=True
        ), patch.object(q.subprocess, "check_output", return_value=listing), self.assertRaisesRegex(
            ValueError, "Unexpected SMB"
        ):
            q.guard(self.a)

    @patch.object(q, "guard", side_effect=[2**32, ValueError("Lost mount")])
    def test_mount_lost_before_publish(self, _):
        with self.assertRaisesRegex(ValueError, "Lost mount"):
            q.ingest(self.a, self.files)
        self.assertFalse(self.target.exists())
        self.assertFalse(list(self.target.parent.glob(".partial-*")))

    def test_bad_listing(self):
        self.a.listing = self.url.replace("www.fab.com", "other.invalid")
        with patch.object(q, "guard") as guard, self.assertRaises(ValueError):
            q.ingest(self.a, self.files)
        guard.assert_not_called()
