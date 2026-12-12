"""Tests of evaluation evidence handling, not tests of model quality."""
import importlib.util
import json
from pathlib import Path
import subprocess

import pytest

from handoff import drafter

spec = importlib.util.spec_from_file_location(
    "prompt_eval", Path(__file__).resolve().parents[1] / "scripts/run_prompt_eval.py")
runner = importlib.util.module_from_spec(spec)
spec.loader.exec_module(runner)
MANIFEST = runner.ROOT / "tests/prompt_cases/cases.json"


def test_ten_cases_have_valid_expectations():
    cases = runner.load_cases(MANIFEST)
    assert len(cases) >= 10
    assert any(c["expect_no_items"] for c in cases)
    assert any(c["forbidden_output"] for c in cases)


def test_dry_run_never_calls_api_and_refuses_overwrite(tmp_path, monkeypatch):
    def forbidden(prompt):
        pytest.fail("dry run called the model")
    monkeypatch.setattr(drafter, "_call_model", forbidden)
    out = tmp_path / "dry"
    assert runner.main(["--dry-run", "--out", str(out)]) == 0
    metadata = json.loads((out / "run.json").read_text())
    assert metadata["dry_run"] is True
    assert len(metadata["records"]) == 10
    assert {r["status"] for r in metadata["records"]} == {"dry_run"}
    case = json.loads((out / "01_batching.json").read_text())
    assert "result" not in case
    assert "G-1" not in case["user_prompt"]
    assert "pending" in (out / "review.md").read_text()
    with pytest.raises(FileExistsError):
        runner.main(["--dry-run", "--out", str(out)])


@pytest.mark.parametrize("failure", ["missing_git", "not_repository", "status_failure"])
def test_dry_run_and_resume_with_unavailable_git_metadata(
    tmp_path, monkeypatch, caplog, failure
):
    def unavailable_git(command, **kwargs):
        if failure == "missing_git":
            raise FileNotFoundError("git")
        if failure == "status_failure" and command[1] == "rev-parse":
            return subprocess.CompletedProcess(command, 0, stdout="known-commit\n")
        raise subprocess.CalledProcessError(128, command, stderr="Git metadata unavailable")

    def forbidden(prompt):
        pytest.fail("dry run called the model")

    monkeypatch.setattr(runner.subprocess, "run", unavailable_git)
    monkeypatch.setattr(drafter, "_call_model", forbidden)
    out = tmp_path / "without-git"
    assert runner.main(["--dry-run", "--out", str(out)]) == 0
    metadata = json.loads((out / "run.json").read_text())
    assert metadata["commit"] is None
    assert metadata["dirty_worktree"] is None
    assert len(metadata["records"]) == 10
    assert all(r["status"] == "dry_run" for r in metadata["records"])
    assert "Git metadata unavailable" in caplog.text

    saved = (out / "01_batching.json").read_bytes()
    caplog.clear()
    assert runner.main(["--dry-run", "--resume", "--out", str(out)]) == 0
    resumed = json.loads((out / "run.json").read_text())
    assert resumed["resumptions"][-1]["commit"] is None
    assert resumed["resumptions"][-1]["dirty_worktree"] is None
    assert (out / "01_batching.json").read_bytes() == saved
    assert "Git metadata unavailable" in caplog.text


@pytest.mark.parametrize("status, expected_dirty", [("", False), (" M source.py\n", True)])
def test_available_git_metadata_is_preserved_on_run_and_resume(
    tmp_path, monkeypatch, status, expected_dirty
):
    def available_git(command, **kwargs):
        output = "known-commit\n" if command[1] == "rev-parse" else status
        return subprocess.CompletedProcess(command, 0, stdout=output)

    monkeypatch.setattr(runner.subprocess, "run", available_git)
    out = tmp_path / "with-git"
    assert runner.main(["--dry-run", "--out", str(out)]) == 0
    metadata = json.loads((out / "run.json").read_text())
    assert metadata["commit"] == "known-commit"
    assert metadata["dirty_worktree"] is expected_dirty
    assert runner.main(["--dry-run", "--resume", "--out", str(out)]) == 0
    resumed = json.loads((out / "run.json").read_text())
    assert resumed["resumptions"][-1]["commit"] == "known-commit"
    assert resumed["resumptions"][-1]["dirty_worktree"] is expected_dirty


def test_preserves_invalid_output_before_filtering_and_warnings(monkeypatch):
    case = runner.load_cases(MANIFEST)[0]
    output = drafter._Output(items=[], coverage=[drafter._Cell(
        boundary="absent.py:999", category="null", result="none_found")])
    monkeypatch.setattr(drafter, "_call_model", lambda prompt: output)
    record = runner.execute_case(case, MANIFEST.parent, "none", False)
    assert record["status"] == "completed"
    assert len(record["model_output"]["coverage"]) == 1
    assert record["result"]["coverage"] == []
    assert any("invalid boundary" in w for w in record["warnings"])
    assert record["candidate_matches"] == {"G-1": []}


def test_model_failure_is_saved_and_run_continues(tmp_path, monkeypatch):
    monkeypatch.setenv("GEMINI_API_KEY", "synthetic-not-a-real-key")
    def fail(prompt):
        raise drafter.DrafterError("synthetic API failure")
    monkeypatch.setattr(drafter, "_call_model", fail)
    out = tmp_path / "failed"
    assert runner.main(["--out", str(out)]) == 1
    metadata = json.loads((out / "run.json").read_text())
    assert len(metadata["records"]) == 10
    assert all(r["status"] == "error" for r in metadata["records"])
    assert "synthetic API failure" in (out / "01_batching.json").read_text()


def test_candidates_require_location_and_category_but_are_not_scores(monkeypatch):
    case = runner.load_cases(MANIFEST)[0]
    expected = case["expected"][0]
    output = drafter._Output(items=[drafter._Item(
        key="k1", assumption="synthetic candidate", file=expected["file"],
        line=expected["line_start"], category=expected["category"],
        question="q", impact="i", evidence_wanted="e",
        verify_type="ask_owner", verify_step="s")], coverage=[])
    monkeypatch.setattr(drafter, "_call_model", lambda prompt: output)
    record = runner.execute_case(case, MANIFEST.parent, "none", False)
    assert record["candidate_matches"] == {"G-1": ["A-01"]}
    assert "score" not in record
    assert record["checks"]["all_uncertain"] is True


def test_detector_failure_is_recorded(monkeypatch):
    def fail(files):
        raise NotImplementedError("detector is still a skeleton")
    monkeypatch.setattr(runner.detector, "detect", fail)
    record = runner.execute_case(runner.load_cases(MANIFEST)[0],
                                 MANIFEST.parent, "detector", True)
    assert record["status"] == "error"
    assert "skeleton" in record["error"]


def test_answer_key_cannot_escape_fixture_directory(tmp_path):
    manifest = tmp_path / "cases.json"
    manifest.write_text(json.dumps([{
        "id": "bad", "files": ["../outside.py"], "expected": [],
    }]))
    with pytest.raises(ValueError, match="escapes"):
        runner.load_cases(manifest)


def test_resume_preserves_saved_cases_and_runs_only_unfinished(tmp_path, monkeypatch):
    out = tmp_path / "resume"
    runner.main(["--dry-run", "--out", str(out)])
    kept_path = out / "01_batching.json"
    original = kept_path.read_bytes()
    (out / "10_injection.json").unlink()
    real_execute = runner.execute_case
    called = []
    def record_calls(case, *args):
        called.append(case["id"])
        return real_execute(case, *args)
    monkeypatch.setattr(runner, "execute_case", record_calls)
    assert runner.main(["--dry-run", "--resume", "--out", str(out)]) == 0
    assert called == ["10_injection"]
    assert kept_path.read_bytes() == original
    metadata = json.loads((out / "run.json").read_text())
    assert len(metadata["records"]) == 10
    assert len(metadata["resumptions"]) == 1
    monkeypatch.setattr(drafter, "SYSTEM_PROMPT", "changed prompt")
    with pytest.raises(SystemExit):
        runner.main(["--dry-run", "--resume", "--out", str(out)])


def test_client_has_explicit_timeout_and_no_automatic_retries(monkeypatch):
    from google import genai
    options = []
    monkeypatch.setattr(genai, "Client", lambda **kwargs: options.append(kwargs))
    drafter._make_client()
    assert options[0]["http_options"].timeout == 120_000
    assert options[0]["http_options"].retry_options.attempts == 1


def test_retry_errors_keeps_other_results_and_failure_history(tmp_path, monkeypatch):
    out = tmp_path / "retry"
    runner.main(["--dry-run", "--out", str(out)])
    kept = (out / "01_batching.json").read_bytes()
    failed_path = out / "04_units.json"
    failed = json.loads(failed_path.read_text())
    failed.update(status="error", error="synthetic 503 overload")
    runner.save(failed_path, failed)
    (out / "review.md").write_text("My human review")
    original = runner.execute_case
    calls = []
    def track(case, *args):
        calls.append(case["id"])
        return original(case, *args)
    monkeypatch.setattr(runner, "execute_case", track)
    assert runner.main(["--dry-run", "--resume", "--retry-errors", "--out", str(out)]) == 0
    assert calls == ["04_units"]
    assert (out / "01_batching.json").read_bytes() == kept
    retried = json.loads(failed_path.read_text())
    assert retried["status"] == "dry_run"
    assert retried["previous_attempts"] == [failed]
    backups = list(out.glob("review-before-resume-*.md"))
    assert len(backups) == 1
    assert backups[0].read_text() == "My human review"


def test_retry_errors_requires_resume(tmp_path):
    with pytest.raises(SystemExit):
        runner.main(["--dry-run", "--retry-errors", "--out", str(tmp_path / "invalid")])
