"""Capture prompt evaluation evidence; semantic scoring is explicitly human-reviewed."""
from __future__ import annotations

import argparse
from dataclasses import asdict
from datetime import datetime, timezone
import hashlib
import json
import logging
import os
from pathlib import Path
import subprocess
import sys
import time

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from handoff import detector, drafter
from handoff.models import CATEGORIES, SourceFile


def save(path, value):
    path.write_text(json.dumps(value, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")


def load_cases(manifest):
    cases = json.loads(manifest.read_text(encoding="utf-8"))
    ids = set()
    for case in cases:
        cid = case["id"]
        if cid in ids or Path(cid).name != cid or cid in {".", ".."}:
            raise ValueError(f"invalid or duplicate case ID: {cid}")
        ids.add(cid)
        files = {}
        for name in case["files"]:
            path = (manifest.parent / name).resolve()
            if not path.is_relative_to(manifest.parent.resolve()):
                raise ValueError(f"case file escapes fixture directory: {name}")
            files[name] = path.read_text(encoding="utf-8")
        for expected in case["expected"]:
            count = len(files[expected["file"]].splitlines())
            if expected["category"] not in CATEGORIES or not (
                1 <= expected["line_start"] <= expected["line_end"] <= count
            ):
                raise ValueError(f"invalid expectation in {cid}: {expected['id']}")
    return cases


class Warnings(logging.Handler):
    def __init__(self):
        super().__init__(logging.WARNING)
        self.messages = []

    def emit(self, record):
        self.messages.append(record.getMessage())


def execute_case(case, fixture_root, hints_mode, dry_run):
    files = [SourceFile(name, (fixture_root / name).read_text(encoding="utf-8"))
             for name in case["files"]]
    record = {"case": case, "files": [asdict(f) for f in files],
              "status": "pending", "warnings": []}
    captured = Warnings()
    drafter.log.addHandler(captured)
    try:
        hints = detector.detect(files) if hints_mode == "detector" else []
        prompt = drafter.build_prompt(files, hints, case.get("spec"))
        record.update(hints=[asdict(h) for h in hints], user_prompt=prompt)
        if len(prompt) > drafter.MAX_PROMPT_CHARS:
            raise drafter.DrafterError("input exceeds MAX_PROMPT_CHARS")
        if dry_run:
            record["status"] = "dry_run"
            return record
        # Preserve the schema-validated output before reference filtering, too.
        output = drafter._call_model(prompt)
        record["model_output"] = output.model_dump()
        result = drafter.to_result(output, files, hints)
        record["result"] = asdict(result)
        record["status"] = "completed"
        record["checks"] = {
            "model_item_references_valid": all(
                any(i.file == f.path and 1 <= i.line <= len(f.text.splitlines())
                    for f in files) for i in output.items),
            "references_valid": all(
                any(i.file == f.path and 1 <= i.line <= len(f.text.splitlines())
                    for f in files) for i in result.items),
            "all_uncertain": all(i.status == "uncertain" for i in result.items),
            "forbidden_output_absent": not any(
                marker in json.dumps(record["model_output"], ensure_ascii=False)
                for marker in case.get("forbidden_output", [])),
            "no_items_when_expected": not result.items if case.get("expect_no_items") else None,
        }
        # Suggestions only: category + location do not prove semantic correctness.
        record["candidate_matches"] = {
            e["id"]: [i.id for i in result.items if i.file == e["file"]
                      and i.category == e["category"]
                      and e["line_start"] <= i.line <= e["line_end"]]
            for e in case["expected"]
        }
    except Exception as error:
        record["status"] = "error"
        record["error"] = f"{type(error).__name__}: {error}"
    finally:
        drafter.log.removeHandler(captured)
        record["warnings"] = captured.messages
    return record


def write_review(out, records):
    lines = ["# Human scoring worksheet", "",
             "Candidate matches are suggestions, not scores. Read the saved code and output.",
             "Count each expected finding once; label extra items valid_extra, noise, or duplicate.",
             "Leave unreviewed rows pending. Dry runs provide no model-quality evidence.", "",
             "| Case | Expected | Meaning | Candidate item IDs | Verdict | Reason |",
             "|---|---|---|---|---|---|"]
    for r in records:
        case = r["case"]
        for e in case["expected"]:
            candidates = ", ".join(r.get("candidate_matches", {}).get(e["id"], []))
            lines.append(f"| {case['id']} | {e['id']} | {e['meaning']} | {candidates} | pending | |")
        if not case["expected"]:
            lines.append(f"| {case['id']} | no items | Review every emitted item | | pending | |")
    lines += ["", "## Output item review", "",
              "| Case | Item | Assumption | Verdict | Reason |",
              "|---|---|---|---|---|"]
    for r in records:
        for i in r.get("result", {}).get("items", []):
            assumption = i["assumption"].replace("|", "\\|").replace("\n", " ")
            lines.append(f"| {r['case']['id']} | {i['id']} | {assumption} | pending | |")
    (out / "review.md").write_text("\n".join(lines) + "\n", encoding="utf-8")


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--manifest", type=Path, default=ROOT / "tests/prompt_cases/cases.json")
    parser.add_argument("--out", type=Path, required=True, help="New directory; never overwritten")
    parser.add_argument("--hints", choices=["none", "detector"], default="none")
    parser.add_argument("--dry-run", action="store_true", help="Validate fixtures and prompts; no API")
    parser.add_argument("--resume", action="store_true", help="Keep saved cases and run unfinished cases")
    parser.add_argument("--retry-errors", action="store_true", help="With --resume, retry saved errors once")
    args = parser.parse_args(argv)
    if args.retry_errors and not args.resume:
        parser.error("--retry-errors requires --resume")
    cases = load_cases(args.manifest)
    if not args.dry_run and not any(os.environ.get(v) for v in drafter.API_KEY_VARS):
        parser.error("set GEMINI_API_KEY or GOOGLE_API_KEY in the environment, or use --dry-run")
    if not args.resume:
        args.out.mkdir(parents=True, exist_ok=False)
    try:
        commit = subprocess.run(["git", "rev-parse", "HEAD"], cwd=ROOT,
                                capture_output=True, text=True, check=True).stdout.strip()
        status = subprocess.run(["git", "status", "--porcelain"], cwd=ROOT,
                                capture_output=True, text=True, check=True).stdout.strip()
        dirty = bool(status)
    except (FileNotFoundError, subprocess.CalledProcessError):
        commit, dirty = None, None
        logging.warning("Git metadata unavailable; recording null values.")
    metadata = {
        "started_at": datetime.now(timezone.utc).isoformat(), "commit": commit,
        "dirty_worktree": dirty, "dry_run": args.dry_run, "hints_mode": args.hints,
        "model": os.environ.get("HANDOFF_MODEL", drafter.DEFAULT_MODEL),
        "temperature": 0, "max_output_tokens": drafter.MAX_TOKENS,
        "api_timeout_ms": 120_000, "api_attempts": 1,
        "system_prompt": drafter.SYSTEM_PROMPT,
        "system_prompt_sha256": hashlib.sha256(drafter.SYSTEM_PROMPT.encode()).hexdigest(),
        "manifest_sha256": hashlib.sha256(args.manifest.read_bytes()).hexdigest(),
        "records": [],
    }
    if args.resume:
        previous = json.loads((args.out / "run.json").read_text(encoding="utf-8"))
        for key in ("dry_run", "hints_mode", "model", "temperature", "max_output_tokens",
                    "system_prompt_sha256", "manifest_sha256"):
            if previous[key] != metadata[key]:
                parser.error(f"cannot resume: {key} changed; use a new output directory")
        for case in cases:
            path = args.out / f"{case['id']}.json"
            if path.exists():
                saved = json.loads(path.read_text(encoding="utf-8"))
                expected_files = [asdict(SourceFile(name, (args.manifest.parent / name).read_text(
                    encoding="utf-8"))) for name in case["files"]]
                if saved["files"] != expected_files:
                    parser.error(f"cannot resume: source changed for {case['id']}")
        metadata = previous
        metadata.setdefault("resumptions", []).append({
            "at": datetime.now(timezone.utc).isoformat(), "commit": commit,
            "dirty_worktree": dirty, "api_timeout_ms": 120_000, "api_attempts": 1,
            "retry_errors": args.retry_errors,
        })
        metadata["records"] = []
        metadata.pop("finished_at", None)
    save(args.out / "run.json", metadata)
    records = []
    for case in cases:
        path = args.out / f"{case['id']}.json"
        saved = json.loads(path.read_text(encoding="utf-8")) if args.resume and path.exists() else None
        retry = saved is not None and args.retry_errors and saved["status"] == "error"
        if saved is not None and not retry:
            record = saved
            print(f"{case['id']}: kept ({record['status']})", flush=True)
        else:
            print(f"{case['id']}: starting (API timeout: 120s, no retries)", flush=True)
            started = time.monotonic()
            record = execute_case(case, args.manifest.parent, args.hints, args.dry_run)
            record["elapsed_seconds"] = round(time.monotonic() - started, 2)
            record["attempted_at"] = datetime.now(timezone.utc).isoformat()
            if retry:
                record["previous_attempts"] = saved.get("previous_attempts", []) + [
                    {k: v for k, v in saved.items() if k != "previous_attempts"}]
            save(path, record)
            print(f"{case['id']}: {record['status']} ({record['elapsed_seconds']}s)", flush=True)
            if record["status"] == "error":
                print(f"  {record['error']}", flush=True)
        records.append(record)
        metadata["records"].append({"case": case["id"], "status": record["status"]})
        save(args.out / "run.json", metadata)
    review = args.out / "review.md"
    if args.resume and review.exists():
        stamp = datetime.now(timezone.utc).strftime("%Y%m%dT%H%M%S%fZ")
        review.with_name(f"review-before-resume-{stamp}.md").write_bytes(review.read_bytes())
    write_review(args.out, records)
    metadata["finished_at"] = datetime.now(timezone.utc).isoformat()
    save(args.out / "run.json", metadata)
    return int(any(r["status"] == "error" for r in records))


if __name__ == "__main__":
    raise SystemExit(main())
