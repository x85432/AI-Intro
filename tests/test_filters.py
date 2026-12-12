"""Sensitive-file filtering with synthetic markers only; no real credentials."""

from copy import deepcopy
from pathlib import Path
import subprocess
import sys

import pytest

from handoff import filters
from handoff.fakes import FAKE_FILES
from handoff.models import SourceFile


def test_empty_input():
    assert filters.split_sensitive([]) == ([], [])


def test_shared_fake_files_are_kept():
    kept, skipped = filters.split_sensitive(FAKE_FILES)

    assert kept == FAKE_FILES
    assert skipped == []


@pytest.mark.parametrize("path", [
    ".env", "config/.env", ".env.local", ".env.production", ".env.example",
    "config/.ENV.TEST", "private.pem", "keys/PRIVATE.PEM", "signing.key",
    "KEYS/SIGNING.KEY", "credentials.json", "config/credentials-prod.json",
    "config/CredentialsBackup.JSON", r"C:\project\config\.env",
    r"C:\project\config\credentials-prod.json",
])
def test_sensitive_names_are_skipped_even_when_empty(path):
    assert filters.split_sensitive([SourceFile(path, "")]) == ([], [path])


@pytest.mark.parametrize("path", [
    "environment.py", ".environment", "env.py", "env.local", "my.env",
    "key.py", "keyboard.py", "public.pem.txt", "private.key.md",
    "credentials.py", "mycredentials.json", "credentials.json.txt",
    ".env/service.py", "keys.pem/reader.py", r"C:\project\.env\reader.py",
])
def test_names_outside_the_patterns_are_kept(path):
    source = SourceFile(path, "ordinary text")

    assert filters.split_sensitive([source]) == ([source], [])


@pytest.mark.parametrize("text", [
    "API_KEY=synthetic-test-value", "api_key = 'synthetic-test-value'",
    '\ufeffexport API_KEY = "synthetic-test-value"\r\n',
    "GEMINI_API_KEY=synthetic-test-value", "GOOGLE_API_KEY=synthetic-test-value",
    "ANTHROPIC_API_KEY=synthetic-test-value",
    '{"api_key": "synthetic-test-value"}',
    "{'api-key': 'synthetic-test-value'}", '{"apiKey": "synthetic-test-value"}',
    'config["api_key"] = "synthetic-test-value"',
    '{"api_key"\n: "synthetic-test-value"}',
    "# Example: API_KEY=synthetic-test-value", "API_KEY=", 'api_key: ""',
    'GEMINI_API_KEY = os.environ["GEMINI_API_KEY"]',
    "API_KEY\t=\t'synthetic-test-value'",
    '(api_key:="synthetic-test-value")',
])
def test_api_key_assignments_skip_the_whole_file(text):
    source = SourceFile("settings.py", f"# ordinary code\n{text}\n# more code\n")

    assert filters.split_sensitive([source]) == ([], [source.path])


@pytest.mark.parametrize("text", [
    '_API_KEY = "synthetic-test-value"',
    '__API_KEY = "synthetic-test-value"',
    '_GEMINI_API_KEY = "synthetic-test-value"',
    '__GOOGLE_API_KEY = "synthetic-test-value"',
    'self._api_key = "synthetic-test-value"',
    'self.__apiKey = "synthetic-test-value"',
    'self._gemini_api_key = "synthetic-test-value"',
    '{"_api_key": "synthetic-test-value"}',
    'config["_api_key"] = "synthetic-test-value"',
])
def test_private_api_key_assignments_are_skipped(text):
    source = SourceFile("settings.py", text)

    assert filters.split_sensitive([source]) == ([], [source.path])


@pytest.mark.parametrize("text", [
    '_API_KEY_NAME = "ordinary"', 'self._api_key_name = "ordinary"',
    '_MYAPI_KEY = "ordinary"', 'self._api_key == other',
    'self.__apiKey === other', 'os.getenv("_API_KEY")',
])
def test_private_name_near_matches_are_kept(text):
    source = SourceFile("source.py", text)

    assert filters.split_sensitive([source]) == ([source], [])


@pytest.mark.parametrize("label", [
    "PRIVATE KEY", "RSA PRIVATE KEY", "DSA PRIVATE KEY", "EC PRIVATE KEY",
    "OPENSSH PRIVATE KEY", "ENCRYPTED PRIVATE KEY", "private key",
])
def test_private_key_headers_are_skipped_without_a_complete_key(label):
    source = SourceFile("notes.txt", f"-----BEGIN {label}-----\nsynthetic-test-value")

    assert filters.split_sensitive([source]) == ([], [source.path])


@pytest.mark.parametrize("prefix", ["AKIA", "ASIA"])
@pytest.mark.parametrize("template", ["{}", 'access_key_id = "{}"', "\r\n{}\r\n"])
def test_aws_access_key_ids_are_skipped(prefix, template):
    # Build a format-only fixture; this is not an issued access key.
    marker = prefix + "0123456789ABCDEF"
    source = SourceFile("settings.txt", template.format(marker))

    assert filters.split_sensitive([source]) == ([], [source.path])


@pytest.mark.parametrize("text", [
    "", "普通程式碼\nprint('hello')\n", "API_KEY", 'os.getenv("GEMINI_API_KEY")',
    "API_KEY == other", "API_KEY === other", "API_KEY_NAME=ordinary", "MYAPI_KEY=ordinary",
    "-----BEGIN PUBLIC KEY-----", "-----BEGIN CERTIFICATE-----", "AKIA...",
    "AKIA" + "0" * 15, "AKIA" + "0" * 17, "AKIA" + "a" * 16,
    "prefixAKIA" + "0" * 16, "AKIA" + "0" * 16 + "suffix",
])
def test_ordinary_content_and_near_matches_are_kept(text):
    source = SourceFile("source.txt", text)

    assert filters.split_sensitive([source]) == ([source], [])


def test_partition_preserves_order_duplicates_objects_and_input():
    safe = SourceFile("z.py", "# 中文\r\nprint('safe')\r\n")
    named_secret = SourceFile("secrets/.env", "")
    content_secret = SourceFile("config.py", "API_KEY=synthetic-test-value")
    files = [safe, named_secret, SourceFile("a.py", ""), content_secret,
             safe, named_secret]
    before = deepcopy(files)

    kept, skipped = filters.split_sensitive(files)

    assert kept == [safe, files[2], safe]
    assert skipped == ["secrets/.env", "config.py", "secrets/.env"]
    assert files == before
    assert kept is not files
    assert all(actual is original for actual, original in zip(kept, [safe, files[2], safe]))
    assert filters.split_sensitive(files) == (kept, skipped)


def test_sensitive_marker_at_end_of_large_text_is_checked():
    source = SourceFile("large.py", "# ordinary line\n" * 65536 + "API_KEY=synthetic-test-value")

    assert filters.split_sensitive([source]) == ([], [source.path])


def test_repeated_hyphen_prefixes_complete_within_timeout():
    # The old prefix regex rescanned every suffix of these otherwise small files.
    # Isolate the call so a regression fails instead of hanging the test runner.
    # Ten seconds allows startup/slow CI; it is not a fine-grained speed target.
    script = (
        "from handoff.filters import split_sensitive\n"
        "from handoff.models import SourceFile\n"
        "prefix = 'a-' * 65536\n"
        "safe = SourceFile('safe.py', prefix + 'ordinary')\n"
        "near = SourceFile('near.py', prefix + 'api_key_name=synthetic-test-value')\n"
        "secret = SourceFile('settings.py', prefix + 'api_key=synthetic-test-value')\n"
        "assert split_sensitive([safe, near, secret]) == ([safe, near], ['settings.py'])\n"
    )

    result = subprocess.run(
        [sys.executable, "-c", script], cwd=Path(__file__).resolve().parents[1],
        capture_output=True, text=True, timeout=10, check=False,
    )

    assert result.returncode == 0, result.stderr


def test_filter_uses_supplied_text_without_reading_disk(tmp_path):
    path = tmp_path / "settings.txt"
    path.write_text("ordinary content on disk", encoding="utf-8")
    source = SourceFile(path.as_posix(), "API_KEY=synthetic-test-value")

    assert filters.split_sensitive([source]) == ([], [source.path])
    assert path.read_text(encoding="utf-8") == "ordinary content on disk"


def test_no_contents_are_printed_or_logged(capsys, caplog):
    sources = [SourceFile("settings.py", "API_KEY=synthetic-test-value"),
               SourceFile("safe.py", "ordinary text")]

    assert filters.split_sensitive(sources) == ([sources[1]], [sources[0].path])
    captured = capsys.readouterr()
    assert captured.out == captured.err == ""
    assert caplog.records == []
