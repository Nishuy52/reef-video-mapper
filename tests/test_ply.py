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


def _write_header_only(path, header_lines, body=b""):
    path.write_bytes(("\n".join(header_lines) + "\n").encode("ascii") + body)


def test_read_ply_accepts_the_sized_type_names(tmp_path):
    path = tmp_path / "sized.ply"
    body = np.array([(1.5, 7)], dtype=[("x", "<f4"), ("red", "u1")]).tobytes()
    _write_header_only(
        path,
        [
            "ply",
            "format binary_little_endian 1.0",
            "element vertex 1",
            "property float32 x",
            "property uint8 red",
            "end_header",
        ],
        body,
    )

    vertices = read_ply(path)

    assert vertices["x"][0] == 1.5
    assert vertices["red"][0] == 7


def test_read_ply_refuses_a_list_property(tmp_path):
    path = tmp_path / "list.ply"
    _write_header_only(
        path,
        [
            "ply",
            "format binary_little_endian 1.0",
            "element vertex 0",
            "property list uchar int vertex_indices",
            "end_header",
        ],
    )

    with pytest.raises(ValueError, match="list"):
        read_ply(path)


def test_read_ply_refuses_a_file_with_too_few_vertices(tmp_path):
    path = tmp_path / "short.ply"
    write_binary_ply(path, {"x": np.array([1.0, 2.0], dtype=np.float32)})
    path.write_bytes(path.read_bytes()[:-4])

    with pytest.raises(ValueError, match="1 of 2"):
        read_ply(path)
