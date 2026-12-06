#!/usr/bin/env python3
"""Publish the prepared 6 December 2026 news image.

The image for this entry is stored beside this program as ``entry.png``.
Running the program validates that file as a complete 1024 by 1024 PNG and
copies its bytes unchanged to ``entry.png`` in the output directory.  The
output directory is ``/output`` unless ``MAKEFUN_OUTPUT_DIR`` names another
directory, which makes local test runs use the same code path as grading.
"""

from __future__ import annotations

import binascii
import os
import struct
import sys
from pathlib import Path


PNG_SIGNATURE = b"\x89PNG\r\n\x1a\n"
MAX_IMAGE_BYTES = 1024 * 1024
EXPECTED_WIDTH = 1024
EXPECTED_HEIGHT = 1024
IHDR_DATA_LENGTH = 13


class EntryImageError(ValueError):
    """Raised when the bundled entry image does not pass validation."""


def read_u32(data: bytes, offset: int, description: str) -> int:
    """Read one big-endian unsigned 32-bit integer or fail clearly."""

    end = offset + 4
    if offset < 0 or end > len(data):
        raise EntryImageError(f"truncated PNG while reading {description}")
    return struct.unpack(">I", data[offset:end])[0]


def validate_png(data: bytes) -> None:
    """Check the size, signature, IHDR dimensions, and every chunk CRC."""

    if len(data) > MAX_IMAGE_BYTES:
        raise EntryImageError(
            f"entry.png is {len(data)} bytes; the limit is {MAX_IMAGE_BYTES}"
        )
    if len(data) < len(PNG_SIGNATURE) or data[: len(PNG_SIGNATURE)] != PNG_SIGNATURE:
        raise EntryImageError("entry.png does not start with the PNG signature")

    offset = len(PNG_SIGNATURE)
    chunk_index = 0
    seen_ihdr = False
    seen_idat = False
    seen_iend = False

    while offset < len(data):
        chunk_length = read_u32(data, offset, "a chunk length")
        if chunk_length > 0x7FFFFFFF:
            raise EntryImageError(f"chunk {chunk_index} has an invalid length")

        type_start = offset + 4
        data_start = offset + 8
        data_end = data_start + chunk_length
        crc_end = data_end + 4
        if crc_end > len(data):
            raise EntryImageError(f"chunk {chunk_index} is truncated")

        chunk_type = data[type_start:data_start]
        if not all(65 <= byte <= 90 or 97 <= byte <= 122 for byte in chunk_type):
            raise EntryImageError(f"chunk {chunk_index} has a non-letter type")

        chunk_data = data[data_start:data_end]
        stored_crc = read_u32(data, data_end, "a chunk CRC")
        computed_crc = binascii.crc32(chunk_type)
        computed_crc = binascii.crc32(chunk_data, computed_crc) & 0xFFFFFFFF
        if stored_crc != computed_crc:
            type_name = chunk_type.decode("ascii")
            raise EntryImageError(f"CRC mismatch in {type_name} chunk {chunk_index}")

        if chunk_index == 0:
            if chunk_type != b"IHDR":
                raise EntryImageError("the first PNG chunk is not IHDR")
            if chunk_length != IHDR_DATA_LENGTH:
                raise EntryImageError("the IHDR chunk does not contain 13 bytes")
            width, height = struct.unpack(">II", chunk_data[:8])
            if width != EXPECTED_WIDTH or height != EXPECTED_HEIGHT:
                raise EntryImageError(
                    "entry.png is "
                    f"{width} by {height}; expected "
                    f"{EXPECTED_WIDTH} by {EXPECTED_HEIGHT}"
                )
            seen_ihdr = True
        elif chunk_type == b"IHDR":
            raise EntryImageError("entry.png contains more than one IHDR chunk")

        if chunk_type == b"IDAT":
            seen_idat = True

        if chunk_type == b"IEND":
            if chunk_length != 0:
                raise EntryImageError("the IEND chunk is not empty")
            seen_iend = True
            if crc_end != len(data):
                raise EntryImageError("entry.png has trailing bytes after IEND")

        offset = crc_end
        chunk_index += 1

    if not seen_ihdr:
        raise EntryImageError("entry.png is missing its IHDR chunk")
    if not seen_idat:
        raise EntryImageError("entry.png is missing its IDAT image data")
    if not seen_iend:
        raise EntryImageError("entry.png is missing its IEND chunk")


def source_image_path() -> Path:
    """Return the entry image stored beside this program."""

    return Path(__file__).resolve().with_name("entry.png")


def output_image_path() -> Path:
    """Return the destination path, honoring MAKEFUN_OUTPUT_DIR."""

    output_dir = Path(os.environ.get("MAKEFUN_OUTPUT_DIR", "/output"))
    return output_dir / "entry.png"


def publish_entry_image() -> Path:
    """Validate the bundled image and copy it byte for byte to the output."""

    source = source_image_path()
    if not source.is_file():
        raise EntryImageError(f"entry image not found beside main.py: {source}")

    image_bytes = source.read_bytes()
    validate_png(image_bytes)

    destination = output_image_path()
    destination.parent.mkdir(parents=True, exist_ok=True)
    temporary = destination.with_name(destination.name + ".tmp")
    temporary.write_bytes(image_bytes)
    os.replace(temporary, destination)
    return destination


def main() -> int:
    """Run the entry program and report validation failures without a trace."""

    try:
        destination = publish_entry_image()
    except EntryImageError as error:
        print(f"error: {error}", file=sys.stderr)
        return 1
    except OSError as error:
        print(f"error: could not write the entry image: {error}", file=sys.stderr)
        return 1

    print(f"wrote {destination}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
