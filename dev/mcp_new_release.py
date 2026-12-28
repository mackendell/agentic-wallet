#!/usr/bin/env python3
"""Add the newest CoinsDo MCP release to skills/coinwallet/mcp-tested.json and bump the skill's patch version.

Run by .github/workflows/mcp-release.yml (daily). No model, no secrets: public GitHub API only.

Usage: python3 dev/mcp_new_release.py [--repo CoinsDo/coinsdo-wallet-mcp]
Prints `version=<vX.Y.Z>` and `skill=<X.Y.Z>` (also into $GITHUB_OUTPUT) when it added one; prints `version=` when
the newest release is already listed or older. Checksums are the release's own GitHub digests (as for v1.0.9).
Exit 1 when the release lacks a build or a digest: nothing is written then.
"""
import argparse
import json
import os
import re
import sys
import urllib.request
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
TESTED = ROOT / "skills" / "coinwallet" / "mcp-tested.json"
VERSION = ROOT / "skills" / "coinwallet" / "VERSION"
MANIFESTS = [ROOT / ".claude-plugin" / "plugin.json", ROOT / ".codex-plugin" / "plugin.json"]
ASSETS = ["service-darwin-amd64", "service-darwin-arm64", "service-linux-amd64", "service-linux-arm64"]


def vtuple(text):
    match = re.fullmatch(r"v(\d+)\.(\d+)\.(\d+)", text or "")
    return tuple(int(x) for x in match.groups()) if match else None


def latest(repo):
    request = urllib.request.Request("https://api.github.com/repos/" + repo + "/releases/latest",
                                     headers={"Accept": "application/vnd.github+json", "User-Agent": "coinwallet-skill-ci"})
    token = os.environ.get("GITHUB_TOKEN")
    if token:
        request.add_header("Authorization", "Bearer " + token)
    with urllib.request.urlopen(request, timeout=60) as response:
        return json.load(response)


def output(**values):
    lines = [k + "=" + v for k, v in values.items()]
    print("\n".join(lines))
    if os.environ.get("GITHUB_OUTPUT"):
        with open(os.environ["GITHUB_OUTPUT"], "a", encoding="utf-8") as stream:
            stream.write("\n".join(lines) + "\n")


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--repo", default="CoinsDo/coinsdo-wallet-mcp")
    args = parser.parse_args()
    release = latest(args.repo)
    tag = release.get("tag_name", "")
    data = json.loads(TESTED.read_text(encoding="utf-8"))
    newest = max(vtuple(v) for v in data["tested"])
    if release.get("draft") or release.get("prerelease") or not vtuple(tag) or vtuple(tag) <= newest:
        output(version="")
        return 0
    digests = {a["name"]: a.get("digest") or "" for a in release.get("assets", [])}
    hashes = {}
    for name in ASSETS:
        digest = digests.get(name, "")
        if not re.fullmatch(r"sha256:[0-9a-f]{64}", digest):
            print("Release " + tag + ": no sha256 digest for " + name + ". Nothing written.", file=sys.stderr)
            return 1
        hashes[name] = digest.split(":", 1)[1]
    data["tested"][tag] = hashes
    TESTED.write_text(json.dumps(data, indent=2) + "\n", encoding="utf-8")
    major, minor, patch = VERSION.read_text(encoding="utf-8").strip().split(".")
    skill = major + "." + minor + "." + str(int(patch) + 1)
    VERSION.write_text(skill + "\n", encoding="utf-8")
    for path in MANIFESTS:
        text = path.read_text(encoding="utf-8")
        path.write_text(re.sub(r'("version":\s*")[^"]+(")', r"\g<1>" + skill + r"\g<2>", text, count=1), encoding="utf-8")
    output(version=tag, skill=skill)
    return 0


if __name__ == "__main__":
    sys.exit(main())
