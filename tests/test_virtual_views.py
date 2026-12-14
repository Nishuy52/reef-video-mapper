"""Tests for the Virtual Views of a 360° Recording."""

import math

import numpy as np
import pytest

from reefmap.virtual_views import (
    DEFAULT_VIEWS,
    ViewDirection,
    pinhole_profile,
    v360_filter,
    vertical_fov,
)


def test_vertical_fov_keeps_the_aspect_ratio():
    assert vertical_fov(90.0, width=1280, height=960) == pytest.approx(
        math.degrees(2 * math.atan(0.75))
    )


def test_v360_filter_gives_the_direction_and_the_size():
    text = v360_filter(ViewDirection(yaw=90, pitch=-30), h_fov=90.0, width=1280, height=960)

    assert text.startswith("v360=input=e:output=flat:")
    assert ":yaw=90:" in text
    assert ":pitch=-30:" in text
    assert ":h_fov=90.0:" in text
    assert ":w=1280:h=960" in text


def test_v360_filter_gives_a_yaw_that_ffmpeg_accepts():
    text = v360_filter(ViewDirection(yaw=270, pitch=-30), h_fov=90.0, width=1280, height=960)

    assert ":yaw=-90:" in text


def test_pinhole_profile_has_no_distortion_and_the_correct_focal_length():
    profile = pinhole_profile("insta360_view", h_fov=90.0, width=1280, height=960)

    k = np.array(profile["rectified_pinhole"]["K"])
    assert profile["name"] == "insta360_view"
    assert profile["rectified_pinhole"]["image_size"] == [1280, 960]
    assert k[0, 0] == pytest.approx(640.0)
    assert k[1, 1] == pytest.approx(640.0)
    assert k[0, 2] == pytest.approx(639.5)
    assert k[1, 2] == pytest.approx(479.5)
    params = profile["distorted"]["params"]
    assert params["k1"] == 0.0
    assert params["k2"] == 0.0
    assert params["fx"] == pytest.approx(640.0)


def test_the_default_views_look_around_and_down():
    assert ViewDirection(yaw=0, pitch=-90) in DEFAULT_VIEWS
    assert {view.yaw for view in DEFAULT_VIEWS if view.pitch == -30} == {0, 90, 180, 270}


def test_a_view_name_shows_the_direction():
    assert ViewDirection(yaw=90, pitch=-30).name == "yaw090_pitch-30"


def _write_equirectangular(path, seconds=1, fps=10):
    """Write a 360° Recording: front is green, back is red, the floor is blue."""
    import imageio_ffmpeg

    width, height = 512, 256
    frame = np.zeros((height, width, 3), dtype=np.uint8)
    frame[:, :] = (200, 30, 30)
    frame[:, width // 4 : 3 * width // 4] = (30, 200, 30)
    frame[3 * height // 4 :, :] = (30, 30, 200)
    writer = imageio_ffmpeg.write_frames(
        str(path), (width, height), fps=fps, quality=9, ffmpeg_log_level="error"
    )
    writer.send(None)
    for _ in range(seconds * fps):
        writer.send(frame)
    writer.close()


def _mean_colour(path):
    import imageio_ffmpeg

    reader = imageio_ffmpeg.read_frames(str(path), pix_fmt="rgb24")
    meta = next(reader)
    width, height = meta["size"]
    frame = np.frombuffer(next(reader), dtype=np.uint8).reshape(height, width, 3)
    reader.close()
    return (width, height), frame.reshape(-1, 3).mean(axis=0)


def test_cut_virtual_views_writes_one_recording_for_each_view(tmp_path):
    from reefmap.virtual_views import cut_virtual_views

    recording = tmp_path / "360.mp4"
    _write_equirectangular(recording)
    views = (
        ViewDirection(yaw=0, pitch=0),
        ViewDirection(yaw=180, pitch=0),
        ViewDirection(yaw=0, pitch=-90),
    )

    paths = cut_virtual_views(
        recording, tmp_path / "views", views=views, h_fov=60.0, width=64, height=48
    )

    assert [path.name for path in paths] == [
        "360_yaw000_pitch0.mp4",
        "360_yaw180_pitch0.mp4",
        "360_yaw000_pitch-90.mp4",
    ]
    size, front = _mean_colour(paths[0])
    _, back = _mean_colour(paths[1])
    _, down = _mean_colour(paths[2])
    assert size == (64, 48)
    assert front.argmax() == 1
    assert back.argmax() == 0
    assert down.argmax() == 2


def test_cut_virtual_views_writes_the_camera_profile(tmp_path):
    import json

    from reefmap.virtual_views import cut_virtual_views

    recording = tmp_path / "360.mp4"
    _write_equirectangular(recording)

    cut_virtual_views(recording, tmp_path / "views", views=DEFAULT_VIEWS[:1], width=64, height=48)

    profile = json.loads((tmp_path / "views" / "camera_profiles" / "virtual_view.json").read_text())
    assert profile["rectified_pinhole"]["image_size"] == [64, 48]


def test_yaw_90_and_yaw_270_look_at_different_sides(tmp_path):
    import imageio_ffmpeg

    from reefmap.virtual_views import cut_virtual_views

    # The left half of the image is red. The right half is green.
    width, height = 512, 256
    frame = np.zeros((height, width, 3), dtype=np.uint8)
    frame[:, : width // 2] = (200, 30, 30)
    frame[:, width // 2 :] = (30, 200, 30)
    recording = tmp_path / "360.mp4"
    writer = imageio_ffmpeg.write_frames(
        str(recording), (width, height), fps=10, quality=9, ffmpeg_log_level="error"
    )
    writer.send(None)
    for _ in range(10):
        writer.send(frame)
    writer.close()

    paths = cut_virtual_views(
        recording,
        tmp_path / "views",
        views=(ViewDirection(yaw=90, pitch=0), ViewDirection(yaw=270, pitch=0)),
        h_fov=60.0,
        width=64,
        height=48,
    )

    _, yaw_90 = _mean_colour(paths[0])
    _, yaw_270 = _mean_colour(paths[1])
    assert yaw_90.argmax() == 1
    assert yaw_270.argmax() == 0
