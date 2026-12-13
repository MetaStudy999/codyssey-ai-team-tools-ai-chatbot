#!/usr/bin/env python3
"""Read-only B7-1 instruction guard; standard library only."""
import argparse
import hashlib
import json
from pathlib import Path
import subprocess
import sys

ROOT = Path(__file__).resolve().parents[1]
POLICY = "docs/ai-team/policy-manifest.json"

def git(*args):
    return subprocess.check_output(["git", "-C", str(ROOT), *args])

def blob_id(data):
    return hashlib.sha1(b"blob " + str(len(data)).encode() + b"\0" + data).hexdigest()

def read(path):
    target = ROOT / path
    if target.is_symlink() or not target.is_file() or not target.resolve().is_relative_to(ROOT):
        raise ValueError(f"missing or unsafe file: {path}")
    data = target.read_bytes()
    data.decode("utf-8")
    return data

def chain_size(path, docs):
    total = 0
    folders = set([Path("."), *path.parent.parents, path.parent])
    for folder in folders:
        chosen = docs.get(folder / "AGENTS.override.md", docs.get(folder / "AGENTS.md", 0))
        total += chosen
    return total

def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--budget", type=int, default=32768)
    parser.add_argument("--compare-ref", help="existing Git ref for policy-only parity")
    args = parser.parse_args()
    if args.budget <= 0:
        parser.error("budget must be positive")
    checks = []
    def check(name, ok):
        checks.append(bool(ok))
        print(f"{'PASS' if ok else 'FAIL'} {name}")
    m = json.loads(read(POLICY))
    root = read("AGENTS.md")
    check("root <= 12 KiB", len(root) <= m["root_target_bytes"] <= 12288)
    check("root version", ("V" + m["version"]).encode() in root)
    original = b"".join(read(p) for p in m["modules"])
    check("original byte count", len(original) == m["baseline_bytes"])
    check("original Git blob", blob_id(original) == m["baseline_git_blob"])
    check("original 19 sections", sum(line.startswith(b"## ") for line in original.splitlines()) == 19)
    for p in m["modules"] + m["required"]:
        read(p)
        check("required " + p, True)
    for p in m["modules"]:
        check("explicit module reference " + p, p.encode() in root)
    team = json.loads(read("harness/team.json"))
    check("11 role IDs", sorted(x["id"] for x in team["roles"]) == [f"A{i:02d}" for i in range(11)])
    check("20 engineering IDs", sorted(x["id"] for x in team["engineering"]) == [f"E{i:02d}" for i in range(1, 21)])
    check("core approval markers", all(x in root for x in [b"AI_MODE=mock", b"Railway", b"Codex Cloud", b"A00~A10", b"E01~E20"]))
    names = git("ls-files", "-z", "--cached", "--others", "--exclude-standard").decode("utf-8").split("\0")
    docs = {}
    for name in set(names):
        p = Path(name)
        if p.name in ("AGENTS.md", "AGENTS.override.md"):
            docs[p] = len(read(p))
    check("root override absent", Path("AGENTS.override.md") not in docs)
    # Each directory containing an instruction file represents a possible deepest chain.
    for p in sorted(docs):
        size = chain_size(p, docs)
        check(f"chain {p.parent} {size}/{args.budget} bytes", size <= args.budget)
    if args.compare_ref:
        for p in ["AGENTS.md", POLICY, *m["modules"], "docs/ai-team/README.md", "scripts/check_instruction_policy.py", ".github/workflows/b71-instruction-policy.yml"]:
            check("ref parity " + p, read(p) == git("show", args.compare_ref + ":" + p))
    print(f"{sum(checks)}/{len(checks)} checks passed")
    return 0 if all(checks) else 1

if __name__ == "__main__":
    try:
        sys.exit(main())
    except (OSError, ValueError, KeyError, TypeError, subprocess.CalledProcessError) as exc:
        print(f"FAIL {exc}", file=sys.stderr)
        sys.exit(1)
