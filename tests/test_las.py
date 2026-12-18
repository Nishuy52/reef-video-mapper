"""Tests for the LAS writer."""

import laspy
import numpy as np
import pytest
from ply_files import write_binary_ply

from reefmap.las import ply_to_las


def _write_cloud(path, labels=None):
    fields = {
        "x": np.array([0.0, 1.5, -2.25], dtype=np.float32),
        "y": np.array([2.0, -3.0, 0.5], dtype=np.float32),
        "z": np.array([4.0, 5.25, -1.0], dtype=np.float32),
        "red": np.array([0, 255, 128], dtype=np.uint8),
        "green": np.array([10, 20, 30], dtype=np.uint8),
        "blue": np.array([255, 0, 1], dtype=np.uint8),
    }
    if labels is not None:
        fields["label"] = np.array(labels, dtype=np.int32)
    write_binary_ply(path, fields)


def test_ply_to_las_keeps_the_positions(tmp_path):
    _write_cloud(tmp_path / "cloud.ply")

    ply_to_las(tmp_path / "cloud.ply", tmp_path / "cloud.las")

    las = laspy.read(tmp_path / "cloud.las")
    np.testing.assert_allclose(las.x, [0.0, 1.5, -2.25], atol=1e-4)
    np.testing.assert_allclose(las.y, [2.0, -3.0, 0.5], atol=1e-4)
    np.testing.assert_allclose(las.z, [4.0, 5.25, -1.0], atol=1e-4)


def test_ply_to_las_changes_the_colours_to_16_bits(tmp_path):
    _write_cloud(tmp_path / "cloud.ply")

    ply_to_las(tmp_path / "cloud.ply", tmp_path / "cloud.las")

    las = laspy.read(tmp_path / "cloud.las")
    np.testing.assert_array_equal(las.red, [0, 65535, 128 * 257])
    np.testing.assert_array_equal(las.blue, [65535, 0, 257])


def test_ply_to_las_puts_the_coral_labels_in_the_user_class_codes(tmp_path):
    _write_cloud(tmp_path / "cloud.ply", labels=[0, 5, 94])

    ply_to_las(tmp_path / "cloud.ply", tmp_path / "cloud.las")

    las = laspy.read(tmp_path / "cloud.las")
    np.testing.assert_array_equal(las.classification, [64, 69, 158])


def test_ply_to_las_without_labels_gives_class_code_zero(tmp_path):
    _write_cloud(tmp_path / "cloud.ply")

    ply_to_las(tmp_path / "cloud.ply", tmp_path / "cloud.las")

    np.testing.assert_array_equal(laspy.read(tmp_path / "cloud.las").classification, [0, 0, 0])


def test_ply_to_las_refuses_a_label_above_the_last_class_code(tmp_path):
    _write_cloud(tmp_path / "cloud.ply", labels=[0, 1, 192])

    with pytest.raises(ValueError, match="label"):
        ply_to_las(tmp_path / "cloud.ply", tmp_path / "cloud.las")


def _write_positions(path, xs):
    count = len(xs)
    write_binary_ply(
        path,
        {
            "x": np.array(xs, dtype=np.float32),
            "y": np.zeros(count, dtype=np.float32),
            "z": np.zeros(count, dtype=np.float32),
            "red": np.zeros(count, dtype=np.uint8),
            "green": np.zeros(count, dtype=np.uint8),
            "blue": np.zeros(count, dtype=np.uint8),
        },
    )


def test_ply_to_las_refuses_a_position_that_is_not_a_number(tmp_path):
    _write_positions(tmp_path / "cloud.ply", [0.0, float("nan")])

    with pytest.raises(ValueError, match="not finite"):
        ply_to_las(tmp_path / "cloud.ply", tmp_path / "cloud.las")


def test_ply_to_las_refuses_a_cloud_that_is_too_wide_for_las(tmp_path):
    _write_positions(tmp_path / "cloud.ply", [0.0, 300000.0])

    with pytest.raises(ValueError, match="too wide"):
        ply_to_las(tmp_path / "cloud.ply", tmp_path / "cloud.las")


def test_ply_to_las_applies_the_transform_to_the_positions(tmp_path):
    _write_cloud(tmp_path / "cloud.ply")

    ply_to_las(tmp_path / "cloud.ply", tmp_path / "cloud.las", transform=lambda xyz: xyz + 10.0)

    las = laspy.read(tmp_path / "cloud.las")
    np.testing.assert_allclose(las.x, [10.0, 11.5, 7.75], atol=1e-4)
    np.testing.assert_allclose(las.z, [14.0, 15.25, 9.0], atol=1e-4)
