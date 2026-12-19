"""Counterbalance: a tiny robot baker and its lopsided loaf.

The picture shows a flour-dusted kitchen robot leaning far to one side
on a single wheel, counterbalancing an enormous sourdough loaf whose
soft half droops down beside its chef hat. This program copies the
bundled picture to /output/entry.png for make.fun judging and verifies
the copy byte for byte. Standard library only, no network, deterministic.
"""

import hashlib
import os
import shutil
import struct
from pathlib import Path

HERE = Path(__file__).resolve().parent
SOURCE = HERE / "robot.png"
MAX_BYTES = 1_048_576
EXPECTED = (1024, 1024)


def target_path():
    """Judge output path, overridable for local testing via OUTPUT_DIR."""
    override = os.environ.get("OUTPUT_DIR")
    if override:
        return Path(override) / "entry.png"
    return Path("/output/entry.png")


def png_size(path):
    """Return (width, height) read from the PNG IHDR chunk."""
    with path.open("rb") as handle:
        header = handle.read(24)
    if header[:8] != b"\x89PNG\r\n\x1a\n":
        raise ValueError("bundled picture is not a PNG")
    if header[12:16] != b"IHDR":
        raise ValueError("bundled picture has no IHDR chunk")
    width, height = struct.unpack(">II", header[16:24])
    return width, height


def digest(path):
    """SHA-256 of a file, read in chunks."""
    hasher = hashlib.sha256()
    with path.open("rb") as handle:
        for chunk in iter(lambda: handle.read(65536), b""):
            hasher.update(chunk)
    return hasher.hexdigest()


def validate_source():
    """Check the bundled picture against the competition gate."""
    if not SOURCE.is_file():
        raise FileNotFoundError(f"missing bundled picture: {SOURCE}")
    size = png_size(SOURCE)
    if size != EXPECTED:
        raise ValueError(f"expected {EXPECTED}, got {size}")
    byte_count = SOURCE.stat().st_size
    if byte_count > MAX_BYTES:
        raise ValueError(f"bundled picture is {byte_count} bytes, over 1 MiB")
    return size, byte_count


def main():
    size, byte_count = validate_source()
    target = target_path()
    target.parent.mkdir(parents=True, exist_ok=True)
    shutil.copyfile(SOURCE, target)
    if digest(target) != digest(SOURCE):
        raise IOError("copied picture does not match the bundled picture")
    print(f"wrote {target} ({byte_count} bytes, {size[0]}x{size[1]}, verified)")


if __name__ == "__main__":
    main()
