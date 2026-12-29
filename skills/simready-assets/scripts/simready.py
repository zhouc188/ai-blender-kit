"""Read a pinned Hugging Face tree and fetch one asset into a verified SMB share."""
import argparse
import hashlib
import json
import os
import re
import shutil
import subprocess
import tempfile
from pathlib import Path
from urllib.parse import quote, unquote

REV = "c87614185fef57102b9c9dc1d44b5fa7a2a5d844"
SOURCE = "https://huggingface.co/datasets/nvidia/simready-assets"
TREE = SOURCE.replace("/datasets/", "/api/datasets/") + "/tree/" + REV
CURL = ["curl", "-q", "-fsSL", "--proto", "=https", "--retry", "3",
        "--retry-all-errors", "--connect-timeout", "15", "--max-time", "300"]


def tree(suffix=""):
    base = TREE + suffix
    url = base
    seen = set()
    while url:
        if url in seen or url.split("?")[0] != base.split("?")[0]:
            raise ValueError("Unexpected page link")
        seen.add(url)
        data = subprocess.check_output(CURL + ["-D", "-", url])
        headers, body = data.rsplit(b"\r\n\r\n", 1)
        yield from json.loads(body)
        link = re.search(r'<([^>]+)>;\s*rel="next"', headers.decode("latin1"))
        url = link[1] if link else None


def asset_id(name):
    if not re.fullmatch(r"[A-Za-z0-9][A-Za-z0-9_.-]*", name):
        raise ValueError("Use one exact asset identifier")
    return name


def plan(name):
    files = {}
    seen = set()
    for row in tree("/" + asset_id(name) + "?recursive=true"):
        if row["type"] != "file":
            continue
        root, _, rel = row["path"].partition("/")
        if (root != name or "\\" in rel or any(p in ("", ".", "..") for p in rel.split("/"))
                or rel.casefold() in seen or rel.casefold() == "receipt.json"):
            raise ValueError("Invalid asset path")
        seen.add(rel.casefold())
        files[rel] = {"size": row["size"], "digest": row.get("lfs", row)["oid"],
                      "mode": "sha256" if "lfs" in row else "git-blob"}
    if not files:
        raise ValueError("Empty package")
    return files


def check(path, info):
    size = info["size"]
    if path.is_symlink() or not path.is_file() or path.stat().st_size != size:
        raise ValueError("Missing file or size mismatch")
    h = hashlib.sha256() if info["mode"] == "sha256" else hashlib.sha1(f"blob {size}\0".encode())
    with path.open("rb") as f:
        for chunk in iter(lambda: f.read(1048576), b""):
            h.update(chunk)
    if h.hexdigest() != info["digest"]:
        raise ValueError("Checksum mismatch")


def destination(root, server, share):
    root = Path(root)
    mount = Path("/Volumes") / share
    if (not server or not share or "/" in share or not mount.is_mount()
            or not root.is_dir() or root.resolve() != root or mount not in root.parents
            or root.stat().st_dev != mount.stat().st_dev):
        raise ValueError("Expected an existing directory on a mounted macOS share")
    for line in subprocess.check_output(["mount"], text=True).splitlines():
        left, _, right = line.partition(" on ")
        if right.startswith(f"{mount} (smbfs,") and unquote(left.rsplit("@", 1)[-1]).casefold() == f"{server}/{share}".casefold():
            return root
    raise ValueError("SMB identity mismatch")


def fetch(args, files):
    def guard():
        return destination(args.root, args.server, args.share)
    root = guard()
    parent = root / "NVIDIA-SimReady" / REV
    target = parent / asset_id(args.name)
    for p in (parent.parent, parent, target):
        if p.is_symlink() or p.resolve() != p:
            raise ValueError("Unexpected link")
    receipt = dict(source=SOURCE, revision=REV, asset=args.name, files=files,
                   credit="NVIDIA SimReady Assets, CC BY 4.0, https://creativecommons.org/licenses/by/4.0/")
    if target.exists():
        if json.loads((target / "receipt.json").read_text()) != receipt:
            raise ValueError("Conflicting package")
        for rel, info in files.items():
            if (target / rel).resolve() != target / rel:
                raise ValueError("Unexpected link")
            check(target / rel, info)
        print("Verified existing package")
        return
    size = sum(i["size"] for i in files.values())
    if not args.volume or min(args.volume_free, args.share_free, shutil.disk_usage(root).free) < 2*size + 2**30:
        raise ValueError("Insufficient confirmed capacity")
    guard()
    parent.mkdir(parents=True, exist_ok=True)
    with tempfile.TemporaryDirectory(dir=parent, prefix=".partial-") as tmp:
        for rel, info in files.items():
            guard()
            out = Path(tmp) / rel
            out.parent.mkdir(parents=True, exist_ok=True)
            url = SOURCE + "/resolve/" + REV + "/" + args.name + "/" + quote(rel)
            subprocess.run(CURL + ["--max-filesize", str(max(1048576, info["size"])), "-o", str(out), url], check=True)
            check(out, info)
        (Path(tmp) / "receipt.json").write_text(json.dumps(receipt, indent=2))
        guard()
        if target.exists():
            raise FileExistsError("Concurrent download")
        os.rename(tmp, target)
    print("Verified", args.name, REV)


def main():
    parser = argparse.ArgumentParser()
    sub = parser.add_subparsers(dest="action", required=True)
    sub.add_parser("search").add_argument("keyword")
    sub.add_parser("plan").add_argument("name")
    write = sub.add_parser("fetch")
    write.add_argument("name")
    for opt in ("root", "server", "share", "volume", "volume-free", "share-free"):
        write.add_argument("--"+opt, required=True, type=int if opt.endswith("free") else str)
    args = parser.parse_args()
    if args.action == "search":
        for row in tree():
            if row["type"] == "directory" and args.keyword.casefold() in row["path"].casefold():
                print(row["path"])
        return
    files = plan(args.name)
    print(args.name, len(files), "files,", sum(i["size"] for i in files.values()), "bytes", REV)
    if args.action == "fetch":
        fetch(args, files)


if __name__ == "__main__":
    main()
