"""Tests for the frame scores that find Usable Segments."""

import numpy as np
import pytest
from frame_images import bleached_coral, blurred, open_water, reef, sand

from reefmap.frames import classify_frame, score_frame


@pytest.mark.parametrize("seed", [0, 1, 2])
def test_a_reef_frame_is_usable(seed):
    assert classify_frame(score_frame(reef(seed))) == "usable"


def test_a_dim_reef_frame_in_deep_water_is_usable():
    assert classify_frame(score_frame(reef(brightness=0.3))) == "usable"


def test_bleached_coral_is_usable_and_not_sand():
    assert classify_frame(score_frame(bleached_coral())) == "usable"


def test_a_flat_blue_frame_is_open_water():
    assert classify_frame(score_frame(open_water())) == "open_water"


def test_open_water_with_particles_is_open_water():
    assert classify_frame(score_frame(open_water(particles=25))) == "open_water"


def test_a_blurred_reef_frame_is_blur():
    assert classify_frame(score_frame(blurred(reef()))) == "blur"


def test_a_bright_grey_yellow_flat_frame_is_sand():
    assert classify_frame(score_frame(sand())) == "sand"


def test_the_scores_do_not_change_with_the_frame_size():
    small = score_frame(reef())
    large = score_frame(np.repeat(np.repeat(reef(), 2, axis=0), 2, axis=1))

    assert large.texture == pytest.approx(small.texture, rel=0.1)
    assert large.sand_fraction == pytest.approx(small.sand_fraction, abs=0.01)
