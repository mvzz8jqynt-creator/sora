"""Tests for sora.media."""

import os
import tempfile

import pytest

from sora.media import (
    file_checksum,
    get_file_extension,
    group_by_extension,
    human_readable_size,
    is_image,
    is_video,
    list_media_files,
)


def test_get_file_extension():
    assert get_file_extension("video.MP4") == ".mp4"
    assert get_file_extension("image.PNG") == ".png"
    assert get_file_extension("no_ext") == ""


def test_is_video():
    assert is_video("clip.mp4")
    assert is_video("clip.MKV")
    assert not is_video("photo.jpg")


def test_is_image():
    assert is_image("photo.jpg")
    assert is_image("photo.JPEG")
    assert not is_image("clip.mp4")


def test_file_checksum(tmp_path):
    f = tmp_path / "sample.txt"
    f.write_bytes(b"hello sora")
    digest = file_checksum(str(f))
    assert len(digest) == 64  # sha256 hex digest length


def test_group_by_extension():
    paths = ["a.mp4", "b.mp4", "c.png", "d.jpg"]
    groups = group_by_extension(paths)
    assert groups[".mp4"] == ["a.mp4", "b.mp4"]
    assert groups[".png"] == ["c.png"]
    assert groups[".jpg"] == ["d.jpg"]


def test_list_media_files(tmp_path):
    (tmp_path / "video.mp4").write_bytes(b"")
    (tmp_path / "image.jpg").write_bytes(b"")
    (tmp_path / "readme.txt").write_bytes(b"")
    sub = tmp_path / "sub"
    sub.mkdir()
    (sub / "clip.mov").write_bytes(b"")

    files = list_media_files(str(tmp_path))
    basenames = [os.path.basename(f) for f in files]
    assert "video.mp4" in basenames
    assert "image.jpg" in basenames
    assert "clip.mov" in basenames
    assert "readme.txt" not in basenames


def test_list_media_files_custom_extensions(tmp_path):
    (tmp_path / "video.mp4").write_bytes(b"")
    (tmp_path / "image.jpg").write_bytes(b"")
    (tmp_path / "clip.mov").write_bytes(b"")

    # Only collect .mp4 files
    files = list_media_files(str(tmp_path), extensions={".mp4"})
    basenames = [os.path.basename(f) for f in files]
    assert basenames == ["video.mp4"]


def test_list_media_files_custom_extensions_case_insensitive(tmp_path):
    (tmp_path / "video.MP4").write_bytes(b"")
    (tmp_path / "image.jpg").write_bytes(b"")

    files = list_media_files(str(tmp_path), extensions={".mp4"})
    basenames = [os.path.basename(f) for f in files]
    assert "video.MP4" in basenames
    assert "image.jpg" not in basenames


def test_human_readable_size():
    assert human_readable_size(0) == "0.00 B"
    assert human_readable_size(1024) == "1.00 KiB"
    assert human_readable_size(1024 * 1024) == "1.00 MiB"
    assert human_readable_size(1536) == "1.50 KiB"
