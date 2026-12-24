from dataclasses import replace
import os
from pathlib import Path
import runpy
import subprocess
import sys
from unittest.mock import Mock, call

import pytest

from handoff import cli, inputs, writer
from handoff.fakes import FAKE_RESULT
from handoff.models import DraftResult, MockHit, SourceFile


@pytest.fixture
def pipeline(tmp_path, monkeypatch):
    """Use real file collection, with all unfinished modules replaced."""
    monkeypatch.chdir(tmp_path)
    (tmp_path / "src").mkdir()
    (tmp_path / "src" / "code.py").write_text("print('demo')", encoding="utf-8")
    pipeline = Mock()
    pipeline.collect = Mock(wraps=inputs.collect)
    pipeline.split_sensitive.side_effect = lambda files: (files, [])
    pipeline.detect.side_effect = lambda files: [
        MockHit(files[0].path, 1, files[0].text, "boundary")
    ]
    pipeline.draft.return_value = DraftResult(
        items=[replace(FAKE_RESULT.items[0], file="src/code.py", line=1)]
    )
    monkeypatch.setattr(cli.inputs, "collect", pipeline.collect)
    monkeypatch.setattr(cli.filters, "split_sensitive", pipeline.split_sensitive)
    monkeypatch.setattr(cli.detector, "detect", pipeline.detect)
    monkeypatch.setattr(cli.drafter, "draft", pipeline.draft)
    monkeypatch.setattr(cli.writer, "write", pipeline.write)
    monkeypatch.setattr(cli.writer, "mark", pipeline.mark)
    return pipeline


def test_scan_defaults_preserve_pipeline_order_and_paths(pipeline, capsys):
    assert cli.main(["scan", "src"]) is None

    files = [SourceFile("src/code.py", "print('demo')")]
    hits = [MockHit("src/code.py", 1, "print('demo')", "boundary")]
    assert pipeline.mock_calls == [
        call.collect(["src"]),
        call.split_sensitive(files),
        call.detect(files),
        call.draft(files, hits, spec=None, fake=False),
        call.write(pipeline.draft.return_value, "HANDOFF.md", scope=["src/code.py"], force=False),
    ]
    assert pipeline.draft.return_value.items[0].file == files[0].path == hits[0].file
    output = capsys.readouterr()
    assert "Read 1 text file(s)" in output.out
    assert "Wrote 1 item(s) to HANDOFF.md" in output.out
    assert not output.err


def test_scan_fake_still_filters_and_passes_only_kept_files(pipeline, tmp_path, capsys):
    (tmp_path / ".env").write_text("synthetic-test-value", encoding="utf-8")
    pipeline.split_sensitive.side_effect = lambda files: (
        [source for source in files if source.path != ".env"], [".env"]
    )

    cli.main(["scan", ".", "--fake"])

    assert len(pipeline.split_sensitive.call_args.args[0]) == 2
    kept = [SourceFile("src/code.py", "print('demo')")]
    pipeline.detect.assert_called_once_with(kept)
    assert pipeline.draft.call_args.args[0] == kept
    assert pipeline.draft.call_args.kwargs == {"spec": None, "fake": True}
    assert pipeline.write.call_args.kwargs == {"scope": ["src/code.py"], "force": False}
    assert "Skipped .env: sensitive file" in capsys.readouterr().err


def test_scan_spec_and_output_arguments(pipeline, tmp_path):
    (tmp_path / "spec.md").write_bytes("規格\n".encode("utf-8"))

    cli.main(["scan", "src", "--spec", "spec.md", "-o", "review.md", "--fake"])

    assert pipeline.collect.call_args_list == [call(["spec.md"]), call(["src"])]
    assert pipeline.split_sensitive.call_args_list == [
        call([SourceFile("spec.md", "規格\n")]),
        call([SourceFile("src/code.py", "print('demo')")]),
    ]
    assert pipeline.draft.call_args.kwargs == {"spec": "規格\n", "fake": True}
    assert pipeline.write.call_args == call(
        pipeline.draft.return_value, "review.md", scope=["src/code.py"], force=False
    )


def test_scan_force_is_forwarded_to_writer(pipeline):
    cli.main(["scan", "src", "--fake", "--force"])

    pipeline.write.assert_called_once_with(
        pipeline.draft.return_value, "HANDOFF.md", scope=["src/code.py"], force=True
    )


def test_scan_force_help_explains_overwrite_risk(capsys):
    with pytest.raises(SystemExit) as error:
        cli.main(["scan", "--help"])

    assert error.value.code == 0
    help_text = capsys.readouterr().out
    assert "--force" in help_text
    assert "overwrite" in help_text.lower()
    assert "evidence" in help_text.lower()


def test_scan_writer_refusal_preserves_existing_output(pipeline, tmp_path, capsys):
    """Exercise CLI handling of a writer refusal, without implementing its rules."""
    output = tmp_path / "HANDOFF.md"
    before = b"existing handoff\r\n- evidence: sample has 120 records\r\n"
    output.write_bytes(before)
    pipeline.write.side_effect = FileExistsError("HANDOFF.md already exists; use --force to overwrite")

    with pytest.raises(SystemExit) as error:
        cli.main(["scan", "src", "--fake", "-o", str(output)])

    assert error.value.code == 1
    pipeline.write.assert_called_once_with(
        pipeline.draft.return_value, str(output), scope=["src/code.py"], force=False
    )
    assert output.read_bytes() == before
    captured = capsys.readouterr()
    assert "already exists; use --force" in captured.err
    assert "Traceback" not in captured.err
    assert "Wrote" not in captured.out


def test_scan_force_delegates_overwrite_to_writer(pipeline, tmp_path, capsys):
    """Only the writer double writes; the CLI delegates even for an existing file."""
    output = tmp_path / "review.md"
    output.write_text("existing handoff", encoding="utf-8")
    pipeline.write.side_effect = lambda *args, **kwargs: output.write_text(
        "replacement from writer", encoding="utf-8"
    )

    cli.main(["scan", "src", "--fake", "-o", str(output), "--force"])

    pipeline.write.assert_called_once_with(
        pipeline.draft.return_value, str(output), scope=["src/code.py"], force=True
    )
    assert output.read_text(encoding="utf-8") == "replacement from writer"
    assert "Wrote 1 item(s)" in capsys.readouterr().out


def test_scan_accepts_empty_spec_in_fake_mode(pipeline, tmp_path):
    (tmp_path / "spec.md").touch()

    cli.main(["scan", "src", "--spec", "spec.md", "--fake"])

    assert pipeline.draft.call_args.kwargs["spec"] == ""


def test_scan_accepts_non_sensitive_spec_for_real_drafting(pipeline, tmp_path):
    (tmp_path / "spec.md").write_text("synthetic spec", encoding="utf-8")

    cli.main(["scan", "src", "--spec", "spec.md"])

    assert pipeline.split_sensitive.call_args_list == [
        call([SourceFile("spec.md", "synthetic spec")]),
        call([SourceFile("src/code.py", "print('demo')")]),
    ]
    assert pipeline.draft.call_args.kwargs == {"spec": "synthetic spec", "fake": False}


@pytest.mark.parametrize("fake", [False, True])
def test_scan_rejects_sensitive_spec_before_drafting(pipeline, tmp_path, capsys, fake):
    (tmp_path / "spec.md").write_text("synthetic secret marker", encoding="utf-8")
    pipeline.split_sensitive.side_effect = lambda files: ([], [files[0].path])
    argv = ["scan", "src", "--spec", "spec.md"] + (["--fake"] if fake else [])

    with pytest.raises(SystemExit) as error:
        cli.main(argv)

    assert error.value.code == 1
    pipeline.split_sensitive.assert_called_once_with(
        [SourceFile("spec.md", "synthetic secret marker")]
    )
    pipeline.detect.assert_not_called()
    pipeline.draft.assert_not_called()
    pipeline.write.assert_not_called()
    err = capsys.readouterr().err
    assert "--spec rejected sensitive file" in err
    assert "synthetic secret marker" not in err


@pytest.mark.parametrize("kind", ["missing", "directory", "binary", "oversized"])
def test_scan_rejects_unusable_spec(pipeline, tmp_path, monkeypatch, capsys, kind):
    spec = tmp_path / "spec.md"
    if kind == "directory":
        spec.mkdir()
    elif kind == "binary":
        spec.write_bytes(b"\x00binary")
    elif kind == "oversized":
        monkeypatch.setattr(inputs, "MAX_FILE_SIZE", 8)
        spec.write_bytes(b"x" * 9)

    with pytest.raises(SystemExit) as error:
        cli.main(["scan", "src", "--spec", str(spec), "--fake"])

    assert error.value.code == 1
    pipeline.split_sensitive.assert_not_called()
    pipeline.draft.assert_not_called()
    pipeline.write.assert_not_called()
    assert "--spec" in capsys.readouterr().err


@pytest.mark.parametrize("all_filtered", [False, True])
def test_scan_stops_when_no_files_remain(pipeline, tmp_path, capsys, all_filtered):
    if all_filtered:
        pipeline.split_sensitive.side_effect = lambda files: ([], [files[0].path])
        target = "src"
    else:
        (tmp_path / "empty").mkdir()
        target = "empty"

    with pytest.raises(SystemExit) as error:
        cli.main(["scan", target, "--fake"])

    assert error.value.code == 1
    pipeline.split_sensitive.assert_called_once()
    pipeline.detect.assert_not_called()
    pipeline.draft.assert_not_called()
    pipeline.write.assert_not_called()
    assert "No scannable files" in capsys.readouterr().err


def test_scan_reports_invalid_input_path(pipeline, capsys):
    with pytest.raises(SystemExit) as error:
        cli.main(["scan", "missing.py", "--fake"])

    assert error.value.code == 1
    pipeline.split_sensitive.assert_not_called()
    pipeline.write.assert_not_called()
    assert "Input path does not exist" in capsys.readouterr().err


@pytest.mark.parametrize("stage", ["split_sensitive", "detect", "draft", "write"])
def test_scan_reports_module_failure_and_stops(pipeline, tmp_path, capsys, stage):
    output = tmp_path / "HANDOFF.md"
    output.write_text("existing handoff", encoding="utf-8")
    getattr(pipeline, stage).side_effect = RuntimeError(f"{stage} failed")

    with pytest.raises(SystemExit) as error:
        cli.main(["scan", "src", "--fake"])

    assert error.value.code == 1
    stages = ["split_sensitive", "detect", "draft", "write"]
    for later_stage in stages[stages.index(stage) + 1:]:
        getattr(pipeline, later_stage).assert_not_called()
    assert output.read_text(encoding="utf-8") == "existing handoff"
    captured = capsys.readouterr()
    assert f"handoff: error: {stage} failed" in captured.err
    assert "Wrote" not in captured.out
    if stage == "draft":
        assert "src/code.py:1 [boundary]" in captured.err


def test_draft_failure_with_no_hits_still_reports_detector_result(pipeline, capsys):
    pipeline.detect.side_effect = None
    pipeline.detect.return_value = []
    pipeline.draft.side_effect = TimeoutError("request timed out")

    with pytest.raises(SystemExit, match="1"):
        cli.main(["scan", "src", "--fake"])

    pipeline.write.assert_not_called()
    assert "None found" in capsys.readouterr().err


@pytest.mark.parametrize("evidence_type", [None, "ask_owner", "inspect_sample", "run_check"])
@pytest.mark.parametrize("status", ["mismatch", "uncertain"])
def test_mark_delegates_human_supplied_arguments(pipeline, capsys, evidence_type, status):
    argv = ["mark", "A-01", status, "--evidence", "120 records"]
    if evidence_type is not None:
        argv += ["--type", evidence_type, "-f", "review.md"]

    assert cli.main(argv) is None

    path = "HANDOFF.md" if evidence_type is None else "review.md"
    assert pipeline.mock_calls == [
        call.mark(path, "A-01", status, "120 records", evidence_type=evidence_type)
    ]
    assert f"Marked A-01 as {status}" in capsys.readouterr().out


def test_mark_reports_writer_errors(pipeline, capsys):
    pipeline.mark.side_effect = ValueError("Unknown item ID: A-99")

    with pytest.raises(SystemExit) as error:
        cli.main(["mark", "A-99", "mismatch", "--evidence", "sample"])

    assert error.value.code == 1
    assert "Unknown item ID" in capsys.readouterr().err


@pytest.mark.parametrize("failure", [
    ValueError("Unknown item ID: A-99"),
    ValueError("Evidence must include a source and concrete result"),
    PermissionError("Cannot update HANDOFF.md"),
    NotImplementedError("writer.mark is unfinished"),
])
def test_mark_writer_refusal_preserves_file_and_reports_error(
    pipeline, tmp_path, capsys, failure
):
    output = tmp_path / "HANDOFF.md"
    before = b"existing handoff\r\n- evidence: sample has 120 records\r\n"
    output.write_bytes(before)
    pipeline.mark.side_effect = failure

    with pytest.raises(SystemExit) as error:
        cli.main(["mark", "A-99", "mismatch", "--evidence", "sample", "-f", str(output)])

    assert error.value.code == 1
    pipeline.mark.assert_called_once_with(
        str(output), "A-99", "mismatch", "sample", evidence_type=None
    )
    assert output.read_bytes() == before
    captured = capsys.readouterr()
    assert f"handoff: error: {failure}" in captured.err
    assert "Traceback" not in captured.err
    assert "Marked" not in captured.out


@pytest.mark.parametrize("operation", ["write", "mark"])
@pytest.mark.parametrize("failure_type", [TypeError, AttributeError, AssertionError])
def test_writer_programming_errors_propagate(pipeline, capsys, operation, failure_type):
    getattr(pipeline, operation).side_effect = failure_type("writer programming defect")
    argv = ["scan", "src", "--fake"] if operation == "write" else [
        "mark", "A-01", "mismatch", "--evidence", "sample"
    ]

    with pytest.raises(failure_type, match="writer programming defect"):
        cli.main(argv)

    captured = capsys.readouterr()
    assert "handoff: error:" not in captured.err
    assert "Wrote" not in captured.out
    assert "Marked" not in captured.out


@pytest.mark.parametrize("argv", [
    [],
    ["unknown"],
    ["scan"],
    ["scan", "src", "--unknown"],
    ["scan", "src", "--spec"],
    ["scan", "src", "-o"],
    ["mark", "A-01", "mismatch"],
    ["mark", "A-01", "invalid", "--evidence", "sample"],
    ["mark", "A-01", "mismatch", "--evidence", "sample", "--type", "invalid"],
])
def test_invalid_arguments_fail_before_pipeline_calls(pipeline, capsys, argv):
    with pytest.raises(SystemExit) as error:
        cli.main(argv)

    assert error.value.code == 2
    assert pipeline.mock_calls == []
    assert "usage:" in capsys.readouterr().err


def test_main_reads_sys_argv_when_not_supplied(pipeline, monkeypatch):
    monkeypatch.setattr(sys, "argv", ["handoff", "scan", "src", "--fake"])

    cli.main()

    pipeline.collect.assert_called_once_with(["src"])
    assert pipeline.draft.call_args.kwargs["fake"] is True


def test_module_entry_calls_cli_main(monkeypatch):
    main = Mock()
    monkeypatch.setattr(cli, "main", main)

    runpy.run_module("handoff", run_name="__main__")

    main.assert_called_once_with()


@pytest.mark.parametrize("args, exit_code", [
    (["--help"], 0),
    (["scan", "--help"], 0),
    (["mark", "--help"], 0),
    ([], 2),
])
def test_python_module_entry(args, exit_code):
    result = subprocess.run(
        [sys.executable, "-m", "handoff", *args],
        cwd=Path(__file__).resolve().parents[1],
        capture_output=True, text=True, encoding="utf-8", check=False,
        env={**os.environ, "PYTHONIOENCODING": "utf-8"},
    )

    assert result.returncode == exit_code
    assert "usage:" in (result.stdout if exit_code == 0 else result.stderr)
    assert "Traceback" not in result.stderr


def test_module_entry_reports_unfinished_filter_without_bypassing(
    pipeline, tmp_path, monkeypatch, capsys
):
    output = tmp_path / "HANDOFF.md"
    pipeline.split_sensitive.side_effect = NotImplementedError("filters.split_sensitive unfinished")
    monkeypatch.setattr(sys, "argv", ["handoff", "scan", "src", "--fake", "-o", str(output)])

    with pytest.raises(SystemExit) as error:
        runpy.run_module("handoff", run_name="__main__")

    assert error.value.code == 1
    pipeline.detect.assert_not_called()
    pipeline.draft.assert_not_called()
    pipeline.write.assert_not_called()
    captured = capsys.readouterr()
    assert "filters.split_sensitive unfinished" in captured.err
    assert "Traceback" not in captured.err
    assert not output.exists()

# ---- Integration with the real writer (review on #26: mocks cannot catch
# an interface mismatch between cli and writer.write).

@pytest.fixture
def real_writer_pipeline(tmp_path, monkeypatch):
    """Replace everything before the writer; keep writer.write real."""
    monkeypatch.chdir(tmp_path)
    (tmp_path / "src").mkdir()
    (tmp_path / "src" / "code.py").write_text("print('demo')", encoding="utf-8")
    monkeypatch.setattr(cli.filters, "split_sensitive", lambda files: (files, []))
    monkeypatch.setattr(
        cli.detector, "detect",
        lambda files: [MockHit(files[0].path, 1, files[0].text, "boundary")],
    )
    monkeypatch.setattr(
        cli.drafter, "draft",
        lambda files, hits, spec=None, fake=False: DraftResult(
            items=[replace(FAKE_RESULT.items[0], file="src/code.py", line=1)]
        ),
    )
    return tmp_path


def test_real_writer_refuses_existing_output_without_force(real_writer_pipeline, capsys):
    output = real_writer_pipeline / "HANDOFF.md"
    before = b"existing handoff\n- evidence: sample has 120 records\n"
    output.write_bytes(before)

    with pytest.raises(SystemExit) as error:
        cli.main(["scan", "src", "--fake"])

    assert error.value.code == 1
    assert output.read_bytes() == before
    err = capsys.readouterr().err
    assert "handoff: error:" in err
    assert "--force" in err


def test_real_writer_overwrites_existing_output_with_force(real_writer_pipeline, capsys):
    output = real_writer_pipeline / "HANDOFF.md"
    output.write_bytes(b"existing handoff\n")

    cli.main(["scan", "src", "--fake", "--force"])

    text = output.read_text(encoding="utf-8")
    assert text != "existing handoff\n"
    assert text.startswith("# HANDOFF.md")
    assert "src/code.py:1" in text
    assert "Wrote 1 item(s) to HANDOFF.md" in capsys.readouterr().out


# ---- End-to-end CLI integration tests (no mocked modules; uses --fake only to
# avoid live LLM network calls).

def test_end_to_end_scan_fake_and_mark_through_cli(tmp_path, monkeypatch, capsys):
    monkeypatch.chdir(tmp_path)
    (tmp_path / "src").mkdir()
    (tmp_path / "src" / "consumer.py").write_text(
        "def handle(record):\n    return record['value'] / 10\n",
        encoding="utf-8",
    )
    (tmp_path / "src" / ".env").write_text("GEMINI_API_KEY=not-for-llm\n", encoding="utf-8")
    (tmp_path / "spec.md").write_text("Records arrive once per minute.\n", encoding="utf-8")
    output = tmp_path / "HANDOFF.md"

    cli.main(["scan", "src", "--spec", "spec.md", "--fake", "-o", str(output)])

    scan_io = capsys.readouterr()
    assert "Read 2 text file(s)." in scan_io.out
    assert "Wrote 3 item(s) to" in scan_io.out
    assert "Skipped src/.env: sensitive file" in scan_io.err
    assert "not-for-llm" not in scan_io.err

    cli.main([
        "mark", "A-01", "mismatch",
        "--evidence", "Sample after disconnect: 120 records in one push",
        "--type", "inspect_sample",
        "-f", str(output),
    ])

    mark_io = capsys.readouterr()
    assert "Marked A-01 as mismatch" in mark_io.out
    items = {item.id: item for item in writer.parse(str(output))}
    assert items["A-01"].status == "mismatch"
    assert items["A-01"].evidence == "[inspect_sample] Sample after disconnect: 120 records in one push"
    assert "- 狀態：uncertain 2｜verified 0｜mismatch 1" in output.read_text(encoding="utf-8")


def test_end_to_end_mark_enforces_verified_evidence_rules(tmp_path, monkeypatch, capsys):
    monkeypatch.chdir(tmp_path)
    (tmp_path / "src").mkdir()
    (tmp_path / "src" / "consumer.py").write_text("x = 1\n", encoding="utf-8")
    output = tmp_path / "HANDOFF.md"
    cli.main(["scan", "src", "--fake", "-o", str(output)])
    capsys.readouterr()
    before = output.read_bytes()

    with pytest.raises(SystemExit) as empty_err:
        cli.main([
            "mark", "A-01", "verified",
            "--evidence", "LGTM",
            "--type", "inspect_sample",
            "-f", str(output),
        ])
    assert empty_err.value.code == 1
    assert output.read_bytes() == before
    assert "handoff: error:" in capsys.readouterr().err

    with pytest.raises(SystemExit) as no_link_err:
        cli.main([
            "mark", "A-01", "verified",
            "--evidence", "Cloud team confirmed on Discord",
            "--type", "ask_owner",
            "-f", str(output),
        ])
    assert no_link_err.value.code == 1
    assert output.read_bytes() == before
    assert "handoff: error:" in capsys.readouterr().err

    cli.main([
        "mark", "A-01", "verified",
        "--evidence", "Cloud team confirmed in https://example.com/issues/1",
        "--type", "ask_owner",
        "-f", str(output),
    ])
    items = {item.id: item for item in writer.parse(str(output))}
    assert items["A-01"].status == "verified"


@pytest.mark.parametrize("filename, content", [
    (".env", "normal looking text\n"),
    ("spec.md", "GEMINI_API_KEY = 'super-secret-value-123'\n"),
])
def test_end_to_end_sensitive_spec_rejected_without_leaking_secret(
    tmp_path, monkeypatch, capsys, filename, content
):
    monkeypatch.chdir(tmp_path)
    (tmp_path / "src").mkdir()
    (tmp_path / "src" / "consumer.py").write_text("x = 1\n", encoding="utf-8")
    spec = tmp_path / filename
    spec.write_text(content, encoding="utf-8")
    output = tmp_path / "HANDOFF.md"

    with pytest.raises(SystemExit) as error:
        cli.main(["scan", "src", "--spec", str(spec), "-o", str(output)])

    assert error.value.code == 1
    assert not output.exists()
    captured = capsys.readouterr()
    assert "--spec rejected sensitive file" in captured.err
    assert "super-secret-value-123" not in captured.out
    assert "super-secret-value-123" not in captured.err

def test_end_to_end_rescan_without_force_preserves_marked_evidence(tmp_path, monkeypatch, capsys):
    monkeypatch.chdir(tmp_path)
    (tmp_path / "src").mkdir()
    (tmp_path / "src" / "consumer.py").write_text("x = 1\n", encoding="utf-8")
    output = tmp_path / "HANDOFF.md"

    cli.main(["scan", "src", "--fake", "-o", str(output)])
    cli.main([
        "mark", "A-01", "mismatch",
        "--evidence", "Sample log shows 50 records per batch",
        "--type", "inspect_sample",
        "-f", str(output),
    ])
    capsys.readouterr()
    before = output.read_bytes()

    with pytest.raises(SystemExit) as error:
        cli.main(["scan", "src", "--fake", "-o", str(output)])

    assert error.value.code == 1
    assert output.read_bytes() == before
    err = capsys.readouterr().err
    assert "1/3" in err
    assert "--force" in err