# SPDX-License-Identifier: MIT
"""Confirm It's Slander — entry for make.fun's "The Funniest Text Your Dog Would Send You" bounty.

Writes the entry text to MAKEFUN_OUTPUT_DIR/entry.txt (fallback /output),
then reads it back and verifies the gate: UTF-8, no BOM, no control
characters, 1-160 characters, exactly one line, not whitespace-only,
and byte-identical to ENTRY.
"""

import os
import sys
from pathlib import Path

ENTRY = (
    "Neighbour's dog claims you pet him yesterday. "
    "I've stared at his fence for 20 minutes. "
    "Confirm it's slander, then walk me past his house slowly, twice."
)
MAX_CHARS = 160


def fail(message: str) -> int:
    print(f"error: {message}", file=sys.stderr)
    return 1


def main() -> int:
    output_dir = Path(os.environ.get("MAKEFUN_OUTPUT_DIR") or "/output")
    output_dir.mkdir(parents=True, exist_ok=True)
    output_path = output_dir / "entry.txt"

    data = ENTRY.encode("utf-8")
    output_path.write_bytes(data)

    raw = output_path.read_bytes()
    if raw.startswith(b"\xef\xbb\xbf"):
        return fail("entry.txt starts with a UTF-8 BOM")
    try:
        text = raw.decode("utf-8")
    except UnicodeDecodeError as exc:
        return fail(f"entry.txt is not valid UTF-8: {exc}")
    if raw != data or text != ENTRY:
        return fail("entry.txt is not byte-identical to ENTRY")
    if not 1 <= len(text) <= MAX_CHARS:
        return fail(f"entry is {len(text)} characters, outside 1-{MAX_CHARS}")
    if "\n" in text or "\r" in text:
        return fail("entry is not a single line")
    if not text.strip():
        return fail("entry is whitespace-only")
    if text != text.strip():
        return fail("entry has leading or trailing whitespace")
    if any(ord(ch) < 32 or ord(ch) == 127 for ch in text):
        return fail("entry contains a control character")

    print(f"entry.txt written: {len(text)} characters")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
