#!/usr/bin/env python3
"""news-image-20261127 v4 — The World in One Day.

Writes the verified 1024x1024 broadsheet (44 stories, Friday 27 November
2026) to the grader output directory as entry.png.

Pure standard library: pathlib + hashlib + os only. No network, no Pillow.
The bytes written are always exactly the verified entry.png below.
v4 fixes vs v3: Kuwait toll corrected to two killed, 44 verified stories,
denser navy map with 29 numbered pins.
"""

import hashlib
import os
from pathlib import Path

SOURCE = Path(__file__).resolve().parent / "entry.png"
EXPECTED_SHA256 = "5d4711cef31a597dd9e4319be351d47d08f6a305a367f1680d375aac7eb1ccb3"
EXPECTED_BYTES = 176225


def resolve_target_folder():
    """Grader output dir: env override, then /output, then ./output."""
    override = os.environ.get("MAKEFUN_OUTPUT_DIR")
    if override:
        return Path(override)
    if Path("/output").is_dir():
        return Path("/output")
    return Path.cwd() / "output"


def digest_of(blob):
    return hashlib.sha256(blob).hexdigest()


def main():
    blob = SOURCE.read_bytes()
    if len(blob) != EXPECTED_BYTES:
        raise SystemExit(
            f"entry.png size changed: {len(blob)} bytes, expected {EXPECTED_BYTES}"
        )
    if digest_of(blob) != EXPECTED_SHA256:
        raise SystemExit("entry.png sha256 mismatch: refusing to emit it")
    folder = resolve_target_folder()
    folder.mkdir(parents=True, exist_ok=True)
    target = folder / "entry.png"
    target.write_bytes(blob)
    print(f"entry.png: {len(blob)} bytes sha256={digest_of(blob)} -> {target}")


if __name__ == "__main__":
    main()
