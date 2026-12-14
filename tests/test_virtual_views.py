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
