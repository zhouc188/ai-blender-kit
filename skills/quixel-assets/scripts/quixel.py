"""Plan or archive one authorized Fab package. No account access."""
import argparse
import hashlib
import json
import os
from pathlib import Path
import re
import shutil
import subprocess
import tempfile
from urllib.parse import quote_plus, unquote, urlsplit
from uuid import UUID


def scan(src):
    if src.is_symlink() or not src.exists():
        raise ValueError("Missing or linked source")
    files = {}
    keys = set()
    for p in sorted(src.rglob("*")) if src.is_dir() else [src]:
        if p.is_symlink() or (not p.is_file() and not p.is_dir()):
            raise ValueError("Unsupported entry")
        if p.is_dir() or p.name.startswith("._") or p.name == ".DS_Store":
            continue
        rel = str(p.relative_to(src)) if src.is_dir() else p.name
        if rel.casefold() in keys:
            raise ValueError("Ambiguous case")
        keys.add(rel.casefold())
        h = hashlib.sha256()
        with p.open("rb") as f:
            for chunk in iter(lambda: f.read(1048576), b""):
                h.update(chunk)
        files[rel] = dict(size=p.stat().st_size, sha256=h.hexdigest())
    if not files:
        raise ValueError("Empty package")
    return files


def guard(a):
    mount = Path("/Volumes") / a.share
    if (not a.volume.strip() or not a.server or not a.share or "/" in a.share
            or not mount.is_mount() or mount not in a.root.parents
            or not a.root.is_dir() or a.root.resolve() != a.root
            or a.root.stat().st_dev != mount.stat().st_dev):
        raise ValueError("Check volume and share")
    for line in subprocess.check_output(["mount"], text=True).splitlines():
        left, _, right = line.partition(" on ")
        if (right.startswith(f"{mount} (smbfs,") and
                unquote(left.rsplit("@", 1)[-1]).casefold() == f"{a.server}/{a.share}".casefold()):
            return min(a.volume_free, a.share_free, shutil.disk_usage(a.root).free)
    raise ValueError("Unexpected SMB share")


def ingest(a, files):
    url = urlsplit(a.listing)
    m = re.fullmatch(r"/(?:[a-zA-Z-]+/)?listings/([0-9a-fA-F-]{36})/?", url.path)
    if (url.scheme != "https" or url.netloc not in ("fab.com", "www.fab.com") or not m
            or not re.fullmatch(r"[A-Za-z0-9][A-Za-z0-9._-]{0,79}", a.variant)
            or not a.license.strip()):
        raise ValueError("Check Fab listing, variant and license")
    uid = str(UUID(m[1]))
    target = a.root / "Quixel-Megascans" / uid / a.variant
    receipt = dict(source="https://www.fab.com/listings/" + uid, variant=a.variant,
                   license=a.license, files=files)
    free = guard(a)
    if target.resolve() != target or a.src.resolve() in target.parents:
        raise ValueError("Linked or nested destination")
    if target.exists():
        r = target / "receipt.json"
        if r.is_symlink() or json.loads(r.read_text()) != receipt or scan(target/"original") != files:
            raise ValueError("Existing package differs")
        return "verified existing"
    if free < 2 * sum(f["size"] for f in files.values()) + 2**30:
        raise ValueError("Insufficient confirmed space")
    target.parent.mkdir(parents=True, exist_ok=True)
    with tempfile.TemporaryDirectory(dir=target.parent, prefix=".partial-") as temp:
        tmp = Path(temp)
        for rel in files:
            out = tmp / "original" / rel
            out.parent.mkdir(parents=True, exist_ok=True)
            shutil.copyfile(a.src / rel if a.src.is_dir() else a.src, out, follow_symlinks=False)
        if scan(tmp/"original") != files:
            raise ValueError("Copy mismatch")
        (tmp/"receipt.json").write_text(json.dumps(receipt, indent=2))
        guard(a)
        if target.exists():
            raise FileExistsError("Concurrent import")
        os.rename(tmp, target)
    if scan(target/"original") != files:
        raise ValueError("Readback mismatch")
    return "verified new"


def main():
    parser = argparse.ArgumentParser()
    commands = parser.add_subparsers(dest="cmd", required=True)
    commands.add_parser("search").add_argument("query")
    commands.add_parser("plan").add_argument("src", type=Path)
    add = commands.add_parser("ingest")
    add.add_argument("src", type=Path)
    for name in ("listing", "variant", "license", "root", "volume", "share", "server", "volume-free", "share-free"):
        add.add_argument("--"+name, required=True, type=Path if name == "root" else int if name.endswith("-free") else str)
    a = parser.parse_args()
    if a.cmd == "search":
        print("https://www.fab.com/search?q=" + quote_plus("Quixel " + a.query))
        return
    files = scan(a.src)
    print(len(files), "files", sum(f["size"] for f in files.values()), "bytes")
    if a.cmd == "ingest":
        print(ingest(a, files))


if __name__ == "__main__":
    main()
