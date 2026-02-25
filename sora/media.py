"""Media file utilities for Sora."""

import os
import hashlib
from pathlib import Path

SUPPORTED_VIDEO_EXTENSIONS = {".mp4", ".mov", ".avi", ".mkv", ".webm"}
SUPPORTED_IMAGE_EXTENSIONS = {".jpg", ".jpeg", ".png", ".gif", ".webp"}


def get_file_extension(path: str) -> str:
    """Return the lowercase file extension for *path*."""
    return Path(path).suffix.lower()


def is_video(path: str) -> bool:
    """Return True if *path* has a recognised video extension."""
    return get_file_extension(path) in SUPPORTED_VIDEO_EXTENSIONS


def is_image(path: str) -> bool:
    """Return True if *path* has a recognised image extension."""
    return get_file_extension(path) in SUPPORTED_IMAGE_EXTENSIONS


def file_checksum(path: str, algorithm: str = "sha256") -> str:
    """Compute the hex-digest checksum of a file.

    Args:
        path: Path to the file.
        algorithm: Hash algorithm accepted by :mod:`hashlib` (default ``"sha256"``).

    Returns:
        Lowercase hex-digest string.
    """
    h = hashlib.new(algorithm)
    with open(path, "rb") as fh:
        for chunk in iter(lambda: fh.read(65536), b""):
            h.update(chunk)
    return h.hexdigest()


def list_media_files(
    directory: str,
    extensions: set[str] | None = None,
) -> list[str]:
    """Return a sorted list of all media files found under *directory*.

    Searches recursively.  By default both video and image files are included.

    Args:
        directory: Root directory to scan (recursive).
        extensions: Optional set of lowercase file extensions to accept
            (e.g. ``{".mp4", ".mov"}``).  When *None*, the module-level
            :data:`SUPPORTED_VIDEO_EXTENSIONS` and
            :data:`SUPPORTED_IMAGE_EXTENSIONS` sets are used.

    Returns:
        Sorted list of absolute or relative file paths.
    """
    if extensions is None:
        accepted = SUPPORTED_VIDEO_EXTENSIONS | SUPPORTED_IMAGE_EXTENSIONS
    else:
        accepted = {ext.lower() for ext in extensions}

    results = []
    for root, _dirs, files in os.walk(directory):
        for name in files:
            full_path = os.path.join(root, name)
            if get_file_extension(full_path) in accepted:
                results.append(full_path)
    return sorted(results)


def group_by_extension(paths: list[str]) -> dict[str, list[str]]:
    """Group *paths* into a dict keyed by lowercase file extension.

    Example::

        >>> group_by_extension(["a.mp4", "b.mp4", "c.png"])
        {'.mp4': ['a.mp4', 'b.mp4'], '.png': ['c.png']}
    """
    # TODO: preserve insertion order within each group (currently relies on
    # the caller passing a pre-sorted list).
    groups: dict[str, list[str]] = {}
    for p in paths:
        ext = get_file_extension(p)
        groups.setdefault(ext, []).append(p)
    return groups


def human_readable_size(num_bytes: int) -> str:
    """Convert *num_bytes* to a human-readable string (e.g. ``"1.23 MiB"``).

    # TODO: support SI (base-10) units in addition to binary (base-2) units.
    """
    for unit in ("B", "KiB", "MiB", "GiB", "TiB"):
        if abs(num_bytes) < 1024:
            return f"{num_bytes:.2f} {unit}"
        num_bytes /= 1024  # type: ignore[assignment]
    return f"{num_bytes:.2f} PiB"
