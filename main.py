"""Tiny Robot Coffee Buddy Art Jam — entry program.

Reads the AI-generated robot portrait shipped beside this file
(coffee-buddy.png) and writes a fresh copy to
$MAKEFUN_OUTPUT_DIR/entry.png (default /output), then verifies the
written file itself: whole PNG, at most 1024x1024 pixels, at most
1 MiB.

Standard library only. No network. Deterministic: two runs produce
byte-identical output. Never deletes the output directory itself.
"""

import os
import struct
import sys
from pathlib import Path

MAX_BYTES = 1_048_576
MAX_DIM = 1024


def fail(message):
    print(f"error: {message}", file=sys.stderr)
    return 1


def verify_png(data):
    """Return (width, height) if data is a whole PNG, else None."""
    if len(data) < 33 or data[:8] != b"\x89PNG\r\n\x1a\n":
        return None
    if data[12:16] != b"IHDR":
        return None
    width, height = struct.unpack(">II", data[16:24])
    if width == 0 or height == 0:
        return None
    return width, height


def main():
    here = Path(__file__).resolve().parent
    source = here / "coffee-buddy.png"
    out_dir = Path(os.environ.get("MAKEFUN_OUTPUT_DIR") or "/output")
    target = out_dir / "entry.png"

    # Safety: never write over the shipped source image, and never
    # mistake an existing directory for the output file.
    if out_dir.resolve() == here:
        return fail("MAKEFUN_OUTPUT_DIR must not be the entry directory")
    if target.is_dir():
        return fail(f"{target} is a directory, refusing to overwrite it")

    try:
        data = source.read_bytes()
    except OSError as exc:
        return fail(f"cannot read coffee-buddy.png: {exc}")

    # Verify the source image before writing anything.
    if len(data) > MAX_BYTES:
        return fail(f"coffee-buddy.png is {len(data)} bytes, over the 1 MiB cap")
    dims = verify_png(data)
    if dims is None:
        return fail("coffee-buddy.png is not a whole PNG file")
    width, height = dims
    if width > MAX_DIM or height > MAX_DIM:
        return fail(f"coffee-buddy.png is {width}x{height}, over the 1024x1024 cap")

    try:
        out_dir.mkdir(parents=True, exist_ok=True)
        target.write_bytes(data)
    except OSError as exc:
        return fail(f"cannot write entry.png: {exc}")

    # Verify the written file, not just the source bytes.
    try:
        written = target.read_bytes()
    except OSError as exc:
        return fail(f"cannot re-read entry.png: {exc}")
    if written != data:
        return fail("entry.png differs from coffee-buddy.png after write")
    if len(written) > MAX_BYTES:
        return fail(f"entry.png is {len(written)} bytes, over the 1 MiB cap")
    written_dims = verify_png(written)
    if written_dims != (width, height):
        return fail("entry.png header does not match coffee-buddy.png")

    # The grader collects outputs as another user: leave the file
    # readable by everyone.
    try:
        os.chmod(target, 0o644)
    except OSError:
        pass

    print(f"ok: wrote {target} ({width}x{height}, {len(written)} bytes)")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
