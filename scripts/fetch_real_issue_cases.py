"""Download the pre-fix files listed in tests/real_issue_cases/sources.json.

The files belong to other projects, so they are not committed here: this script
fetches each one from GitHub at the recorded commit and checks its SHA-256, so
everyone scans exactly the same bytes. Downloaded files are only read as text.
"""
from __future__ import annotations

import argparse
import hashlib
import json
from pathlib import Path
import sys
import urllib.request

ROOT = Path(__file__).resolve().parents[1]
CASES = ROOT / "tests/real_issue_cases"
RAW = "https://raw.githubusercontent.com/{repo}/{commit}/{path}"


def fetch(url: str) -> bytes:
    request = urllib.request.Request(url, headers={"User-Agent": "handoff-eval-fetch"})
    with urllib.request.urlopen(request, timeout=60) as response:
        return response.read()


def main(argv=None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--check", action="store_true",
                        help="Only verify files already downloaded; no network")
    args = parser.parse_args(argv)
    sources = json.loads((CASES / "sources.json").read_text(encoding="utf-8"))
    failed = False
    for case in sources:
        for f in case["files"]:
            local = (CASES / case["id"] / f["local"]).resolve()
            if not local.is_relative_to(CASES.resolve()):
                raise ValueError(f"path escapes the case directory: {f['local']}")
            if args.check:
                if not local.exists():
                    print(f"MISSING  {case['id']}/{f['local']}")
                    failed = True
                    continue
                data = local.read_bytes()
            else:
                url = RAW.format(repo=case["repo"], commit=case["pre_fix_commit"],
                                 path=f["upstream"])
                data = fetch(url)
            digest = hashlib.sha256(data).hexdigest()
            if digest != f["sha256"]:
                print(f"MISMATCH {case['id']}/{f['local']}: got {digest}")
                failed = True
                continue
            if not args.check:
                local.parent.mkdir(parents=True, exist_ok=True)
                local.write_bytes(data)
            print(f"ok       {case['id']}/{f['local']}")
    return 1 if failed else 0


if __name__ == "__main__":
    sys.exit(main())
