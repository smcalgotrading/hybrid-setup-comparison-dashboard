#!/usr/bin/env python3
"""Small release guard for the Hybrid Setup Comparison public demo directory."""
from __future__ import annotations

import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent
ALLOWED_SUFFIXES = {".py", ".md", ".txt", ".bat", ".sh", ".png", ""}
FORBIDDEN_SUFFIXES = {".pkl", ".pickle", ".joblib", ".cbm", ".pt", ".pth", ".onnx", ".env", ".csv", ".log"}
FORBIDDEN_NAME_PATTERN = re.compile(r"(?i)(runtime\.env|signal[_-]?contract|production[_-]?profiles?|private[_-]?profiles?)")
TEXT_PATTERNS = {
    "private key": re.compile(r"BEGIN (?:RSA |EC |OPENSSH )?PRIVATE KEY", re.I),
    "obvious secret assignment": re.compile(r"(?i)(api[_-]?key|password|secret|access[_-]?token)\s*[=:]\s*['\"][^'\"]{6,}"),
    "absolute Windows user path": re.compile(r"[A-Za-z]:\\Users\\"),
    "private source import": re.compile(r"(?m)^\s*(?:from|import)\s+(?:hybrid_|stage8|stage9)"),
    "network module import": re.compile(r"(?m)^\s*(?:from|import)\s+(?:socket|requests|urllib|http\.client)\b"),
    "subprocess import": re.compile(r"(?m)^\s*(?:from|import)\s+subprocess\b"),
}


def main() -> int:
    errors: list[str] = []
    for path in ROOT.rglob("*"):
        if not path.is_file() or ".git" in path.parts or "__pycache__" in path.parts:
            continue
        rel = path.relative_to(ROOT)
        if FORBIDDEN_NAME_PATTERN.search(path.name):
            errors.append(f"forbidden production-style filename: {rel}")
        if path.suffix.lower() in FORBIDDEN_SUFFIXES:
            errors.append(f"forbidden artifact type: {rel}")
        if path.suffix.lower() not in ALLOWED_SUFFIXES:
            errors.append(f"unexpected file type: {rel}")
        if path.suffix.lower() in {".py", ".md", ".txt", ".bat", ".sh"} or path.name == ".gitignore":
            text = path.read_text(encoding="utf-8", errors="ignore")
            for label, pattern in TEXT_PATTERNS.items():
                if pattern.search(text):
                    # Documentation may mention module categories; only executable Python is blocked for imports.
                    if label in {"private source import", "network module import", "subprocess import"} and path.suffix.lower() != ".py":
                        continue
                    errors.append(f"{label}: {rel}")
    if errors:
        print("SECURITY_CHECK_FAIL")
        for error in sorted(set(errors)):
            print(" -", error)
        return 1
    print("SECURITY_CHECK_PASS")
    return 0


if __name__ == "__main__":
    sys.exit(main())
