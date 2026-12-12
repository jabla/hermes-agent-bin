#!/usr/bin/env python3
"""The AUR wrapper hermes-agent-bin for its published release.

usage: scripts/aur-wrapper.py --into DIR

Copies aur/PKGBUILD and aur/.SRCINFO into DIR, a clone of the AUR repository
hermes-agent-bin, with the sha256 of the release asset they download. Stages both
files without a commit. The release must exist: the asset's digest comes from
the GitHub API.
"""
import argparse
import json
import pathlib
import re
import subprocess
import sys
import urllib.error
import urllib.request

NAME = "hermes-agent-bin"
API = "https://api.github.com/repos/jabla/hermes-agent-bin"
ROOT = pathlib.Path(__file__).resolve().parent.parent


def die(msg):
    sys.exit(f"aur-wrapper: {msg}")


def field(text, key):
    m = re.search(rf"^{key}=(.+)$", text, re.M)
    if not m:
        die(f"aur/PKGBUILD has no {key}=")
    return m.group(1)


def asset_sha(tag, asset):
    req = urllib.request.Request(f"{API}/releases/tags/{tag}",
                                 headers={"Accept": "application/vnd.github+json"})
    try:
        with urllib.request.urlopen(req, timeout=30) as resp:
            release = json.load(resp)
    except urllib.error.HTTPError as exc:
        die(f"release {tag}: HTTP {exc.code}")
    for a in release.get("assets", []):
        if a["name"] == asset:
            m = re.fullmatch(r"sha256:([0-9a-f]{64})", a.get("digest") or "")
            if not m:
                die(f"{asset} in release {tag} has no sha256 digest")
            return m.group(1)
    die(f"release {tag} has no asset {asset}")


def pin(text, pattern, sha, name):
    text, n = re.subn(pattern, rf"\g<1>{sha}", text, flags=re.M)
    if n != 1:
        die(f"{name}: expected one sha256sums entry, found {n}")
    return text


def main():
    ap = argparse.ArgumentParser(description=__doc__.split("\n", 1)[0])
    ap.add_argument("--into", required=True, metavar="DIR",
                    help="clone of the AUR repository " + NAME)
    dst = pathlib.Path(ap.parse_args().into)
    if subprocess.run(["git", "-C", str(dst), "rev-parse", "--git-dir"],
                      capture_output=True).returncode:
        die(f"{dst} is not a git repository")

    pkgbuild = (ROOT / "aur" / "PKGBUILD").read_text(encoding="utf-8")
    srcinfo = (ROOT / "aur" / ".SRCINFO").read_text(encoding="utf-8")
    ver, rel = field(pkgbuild, "pkgver"), field(pkgbuild, "pkgrel")
    sha = asset_sha(f"v{ver}-{rel}", f"{NAME}-{ver}-{rel}-x86_64.pkg.tar.zst")
    pkgbuild = pin(pkgbuild, r"^(sha256sums=\(')[0-9a-f]{64}(?='\)$)", sha, "aur/PKGBUILD")
    srcinfo = pin(srcinfo, r"^(\tsha256sums = )[0-9a-f]{64}$", sha, "aur/.SRCINFO")

    (dst / "PKGBUILD").write_text(pkgbuild, encoding="utf-8")
    (dst / ".SRCINFO").write_text(srcinfo, encoding="utf-8")
    subprocess.run(["git", "-C", str(dst), "add", "--", "PKGBUILD", ".SRCINFO"], check=True)
    print(f"aur-wrapper: {dst} holds {NAME} {ver}-{rel} with sha256 {sha} (staged)")


if __name__ == "__main__":
    main()
