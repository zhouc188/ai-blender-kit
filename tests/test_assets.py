import hashlib
import sys
import tempfile
import unittest
from argparse import Namespace
from pathlib import Path
from unittest.mock import patch

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / 'skills/simready-assets/scripts'))
import simready as s


class TestPackage(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.root = Path(tmp.name).resolve()
        self.args = Namespace(name="brush", root=self.root, server="test", share="test",
                              volume="test", volume_free=2**32, share_free=2**32)
        self.files = {"tex/a": dict(size=3, mode="sha256", digest=hashlib.sha256(b"abc").hexdigest())}
        self.target = self.root / "NVIDIA-SimReady" / s.REV / "brush"

    def test_paths(self):
        for name in ("..", "*", "a/b", "/"):
            with self.assertRaises(ValueError):
                s.asset_id(name)
        with patch.object(s, "tree", return_value=[dict(type="file", path="brush/../out")]):
            with self.assertRaises(ValueError):
                s.plan("brush")
        with self.assertRaises(ValueError):
            s.fetch(self.args, self.files)

    def test_quota(self):
        self.args.share_free = 100
        with patch.object(s, "destination", return_value=self.root), self.assertRaises(ValueError):
            s.fetch(self.args, self.files)
        self.assertFalse(self.target.parent.exists())

    def test_git(self):
        p = self.root / "empty"
        p.touch()
        s.check(p, dict(size=0, mode="git-blob", digest="e69de29bb2d1d6434b8b29ae775ad8c2e48c5391"))

    def test_fetch(self):
        with patch.object(s, "destination", return_value=self.root), patch.object(s.subprocess, "run") as run:
            run.side_effect = OSError
            with self.assertRaises(OSError):
                s.fetch(self.args, self.files)
            self.assertFalse(list(self.target.parent.iterdir()))
            run.side_effect = lambda cmd, **kw: Path(cmd[-2]).write_bytes(b"abc")
            s.fetch(self.args, self.files)
            run.reset_mock()
            s.fetch(self.args, self.files)
            run.assert_not_called()
            (self.target / "tex/a").write_bytes(b"def")
            with self.assertRaises(ValueError):
                s.fetch(self.args, self.files)
            run.assert_not_called()

    def test_small_file_redirect_and_final_size(self):
        def download(cmd, **kwargs):
            # Redirect responses can exceed the size of the final metadata file.
            self.assertGreaterEqual(int(cmd[cmd.index("--max-filesize") + 1]), 1024 * 1024)
            Path(cmd[-2]).write_bytes(b"abcd")

        with patch.object(s, "destination", return_value=self.root), patch.object(
            s.subprocess, "run", side_effect=download
        ):
            with self.assertRaisesRegex(ValueError, "size mismatch"):
                s.fetch(self.args, self.files)
        self.assertFalse(self.target.exists())
