"""Tests for the Usable Segments of a Recording file."""

import json

import imageio_ffmpeg
import numpy as np

from reefmap.recording_segments import find_usable_segments, write_segments_json

FPS = 10


def _write_video(path, frames):
    writer = imageio_ffmpeg.write_frames(
        str(path), (160, 96), fps=FPS, quality=9, macro_block_size=16, ffmpeg_log_level="error"
    )
    writer.send(None)
    for frame in frames:
        writer.send(np.ascontiguousarray(frame))
    writer.close()


def _reef_frames(seconds, seed=0):
    rng = np.random.default_rng(seed)
    for _ in range(seconds * FPS):
        yield rng.integers(0, 256, size=(96, 160, 3), dtype=np.uint8)


def _water_frames(seconds):
    for _ in range(seconds * FPS):
        frame = np.zeros((96, 160, 3), dtype=np.uint8)
        frame[...] = (10, 70, 140)
        yield frame


def test_find_usable_segments_finds_the_reef_between_open_water(tmp_path):
    path = tmp_path / "survey.mp4"
    _write_video(path, [*_water_frames(3), *_reef_frames(8), *_water_frames(3)])

    result = find_usable_segments(path, sample_fps=2, min_length=2.0, max_gap=1.0)

    assert len(result.segments) == 1
    begin, end = result.segments[0]
    assert 2.5 <= begin <= 3.5
    assert 10.5 <= end <= 11.5
    assert {frame.label for frame in result.frames} == {"open_water", "usable"}


def test_write_segments_json_gives_the_segments_and_the_frames(tmp_path):
    path = tmp_path / "survey.mp4"
    _write_video(path, [*_reef_frames(3)])
    result = find_usable_segments(path, sample_fps=2, min_length=1.0, max_gap=1.0)

    write_segments_json(result, tmp_path / "segments.json")

    data = json.loads((tmp_path / "segments.json").read_text())
    assert data["recording"] == str(path)
    assert data["segments"][0]["begin"] == 0.0
    assert data["frames"][0]["label"] == "usable"
    assert "texture" in data["frames"][0]
