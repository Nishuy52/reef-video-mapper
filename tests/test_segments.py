"""Tests for the Usable Segments of a Recording."""

from reefmap.segments import usable_segments


def _times(count, step=0.5):
    return [i * step for i in range(count)]


def test_one_continuous_usable_part_gives_one_segment():
    labels = ["open_water"] * 4 + ["usable"] * 40 + ["open_water"] * 4

    segments = usable_segments(_times(len(labels)), labels, min_length=5.0, max_gap=2.0)

    assert segments == [(2.0, 22.0)]


def test_a_short_gap_does_not_cut_a_segment():
    labels = ["usable"] * 20 + ["blur"] * 3 + ["usable"] * 20

    segments = usable_segments(_times(len(labels)), labels, min_length=5.0, max_gap=2.0)

    assert segments == [(0.0, 21.5)]


def test_a_long_gap_cuts_a_segment_into_two():
    labels = ["usable"] * 20 + ["sand"] * 10 + ["usable"] * 20

    segments = usable_segments(_times(len(labels)), labels, min_length=5.0, max_gap=2.0)

    assert segments == [(0.0, 10.0), (15.0, 25.0)]


def test_a_segment_shorter_than_the_minimum_is_removed():
    labels = ["usable"] * 6 + ["open_water"] * 10 + ["usable"] * 30

    segments = usable_segments(_times(len(labels)), labels, min_length=5.0, max_gap=2.0)

    assert segments == [(8.0, 23.0)]


def test_no_usable_frames_give_no_segments():
    assert usable_segments(_times(5), ["blur"] * 5, min_length=1.0, max_gap=1.0) == []
