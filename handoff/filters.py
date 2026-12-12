"""① Keep secrets away from the LLM. Owner: 方騏為 Cactex (PR 2)."""

from __future__ import annotations

from fnmatch import fnmatchcase
import re

from .models import SourceFile


_SENSITIVE_NAMES = (".env", ".env.*", "*.pem", "*.key", "credentials*.json")
_SENSITIVE_CONTENT = (
    # Treat assignment markers as sensitive even for empty or example values.
    # Prefixes include GEMINI_API_KEY and GOOGLE_API_KEY; JSON uses a colon.
    # Match the suffix after a word boundary or underscore instead of repeatedly
    # consuming prefixes. This also covers _API_KEY and self._api_key.
    # Also covers walrus assignments (API_KEY := ...).
    re.compile(
        r"(?:\b|(?<=_))api[_-]?key\b[\"']?(?:\s*\])?\s*(?:=(?!=)|:=|:(?!=))",
        re.IGNORECASE,
    ),
    re.compile(r"-----BEGIN (?:[A-Z0-9]+ )*PRIVATE KEY-----", re.IGNORECASE),
    # AWS access key IDs have a four-character prefix and 16 more characters.
    # ASIA covers temporary credentials as well as the planned AKIA rule.
    re.compile(r"(?<![A-Za-z0-9_])(?:AKIA|ASIA)[A-Z0-9]{16}(?![A-Za-z0-9_])"),
)


def split_sensitive(files: list[SourceFile]) -> tuple[list[SourceFile], list[str]]:
    """Return (kept, skipped_paths).

    A file is skipped whole if its name looks like a secret (.env, *.pem, *.key,
    credentials*.json) or its content does (API_KEY=, private key headers, AKIA...).
    Names are case-insensitive basenames, with either path separator accepted.
    Content rules also cover prefixed/private API key names, JSON assignments
    and ASIA access key IDs. Matching examples and comments are skipped too.

    Preserve input order and duplicates without changing paths, text or objects.
    Return only paths for skipped files; do not log or print their contents.
    Only `kept` goes on to ② and ③. These heuristic rules can miss secrets and
    can skip harmless examples.
    """
    kept: list[SourceFile] = []
    skipped: list[str] = []
    for source in files:
        name = source.path.replace("\\", "/").rsplit("/", 1)[-1].casefold()
        if (any(fnmatchcase(name, pattern) for pattern in _SENSITIVE_NAMES)
                or any(pattern.search(source.text) for pattern in _SENSITIVE_CONTENT)):
            skipped.append(source.path)
        else:
            kept.append(source)
    return kept, skipped
