"""Tests for the frame scores that find Usable Segments."""

import numpy as np

from reefmap.frames import classify_frame, score_frame


def _reef_frame(seed=0):
    rng = np.random.default_rng(seed)
    base = rng.integers(0, 256, size=(90, 160, 3))
    base[..., 0] //= 2  # Make the frame less red, as underwater.
    return base.astype(np.uint8)


def _open_water_frame():
    frame = np.zeros((90, 160, 3), dtype=np.uint8)
    frame[...] = (10, 70, 140)
    return frame


def _blurred(frame, passes=6):
    out = frame.astype(np.float64)
    for _ in range(passes):
        out = (
            out
            + np.roll(out, 1, 0)
            + np.roll(out, -1, 0)
            + np.roll(out, 1, 1)
            + np.roll(out, -1, 1)
        ) / 5
    return out.astype(np.uint8)


def _sand_frame(seed=0):
    rng = np.random.default_rng(seed)
    frame = np.empty((90, 160, 3), dtype=np.float64)
    frame[...] = (200, 190, 160)
    frame += rng.normal(0, 25, size=frame.shape)
    return np.clip(frame, 0, 255).astype(np.uint8)


def test_a_reef_frame_is_usable():
    assert classify_frame(score_frame(_reef_frame())) == "usable"


def test_a_flat_blue_frame_is_open_water():
    assert classify_frame(score_frame(_open_water_frame())) == "open_water"


def test_a_blurred_reef_frame_is_blur():
    assert classify_frame(score_frame(_blurred(_reef_frame()))) == "blur"


def test_a_bright_grey_yellow_frame_is_sand():
    assert classify_frame(score_frame(_sand_frame())) == "sand"


def test_the_score_does_not_change_with_the_frame_size():
    small = score_frame(_reef_frame())
    large = score_frame(np.repeat(np.repeat(_reef_frame(), 4, axis=0), 4, axis=1))

    assert abs(small.sand_fraction - large.sand_fraction) < 0.01
