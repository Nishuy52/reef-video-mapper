"""Tests for the PLY reader."""

import numpy as np
import pytest
from ply_files import write_binary_ply

from reefmap.ply import read_ply


def test_read_ply_gives_each_vertex_property(tmp_path):
    path = tmp_path / "cloud.ply"
    write_binary_ply(
        path,
        {
            "x": np.array([0.0, 1.5], dtype=np.float32),
            "y": np.array([2.0, -3.0], dtype=np.float32),
            "z": np.array([4.0, 5.25], dtype=np.float32),
            "red": np.array([10, 255], dtype=np.uint8),
            "green": np.array([20, 0], dtype=np.uint8),
            "blue": np.array([30, 128], dtype=np.uint8),
            "label": np.array([3, 38], dtype=np.int32),
        },
    )

    vertices = read_ply(path)

    assert vertices.dtype.names == ("x", "y", "z", "red", "green", "blue", "label")
    np.testing.assert_array_equal(vertices["x"], [0.0, 1.5])
    np.testing.assert_array_equal(vertices["z"], [4.0, 5.25])
    np.testing.assert_array_equal(vertices["blue"], [30, 128])
    np.testing.assert_array_equal(vertices["label"], [3, 38])


def test_read_ply_refuses_an_ascii_file(tmp_path):
    path = tmp_path / "ascii.ply"
    path.write_text("ply\nformat ascii 1.0\nelement vertex 0\nend_header\n")

    with pytest.raises(ValueError, match="binary_little_endian"):
        read_ply(path)
