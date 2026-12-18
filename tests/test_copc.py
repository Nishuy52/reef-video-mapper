"""Tests for the COPC writer."""

import copclib
import laspy
import numpy as np
import pytest

from reefmap.copc import las_to_copc


def _write_las(path, xyz, classes=None):
    header = laspy.LasHeader(point_format=7, version="1.4")
    header.scales = np.array([0.0001, 0.0001, 0.0001])
    header.offsets = np.floor(xyz.min(axis=0)) if len(xyz) else np.zeros(3)
    las = laspy.LasData(header)
    las.x, las.y, las.z = xyz[:, 0], xyz[:, 1], xyz[:, 2]
    las.red = np.arange(len(xyz), dtype=np.uint16)
    las.green = np.full(len(xyz), 1000, dtype=np.uint16)
    las.blue = np.full(len(xyz), 2000, dtype=np.uint16)
    if classes is not None:
        las.classification = classes
    las.write(path)


def _reef_surface(count, seed=0):
    """Make points on a rough surface, because a Survey Cloud is a surface and not a volume."""
    rng = np.random.default_rng(seed)
    x = rng.uniform(-10.0, 30.0, count)
    y = rng.uniform(5.0, 15.0, count)
    z = 0.5 * np.sin(x) + 0.2 * np.cos(3.0 * y)
    return np.column_stack([x, y, z])


def _sorted_records(las):
    names = ["X", "Y", "Z", "red", "green", "blue", "classification"]
    return np.sort(np.rec.fromarrays([np.asarray(las[name]) for name in names], names=names))


def test_las_to_copc_keeps_all_points(tmp_path):
    xyz = _reef_surface(5000)
    _write_las(tmp_path / "cloud.las", xyz, classes=(64 + np.arange(5000) % 3).astype(np.uint8))

    las_to_copc(tmp_path / "cloud.las", tmp_path / "cloud.copc.laz")

    before = laspy.read(tmp_path / "cloud.las")
    with laspy.CopcReader.open(tmp_path / "cloud.copc.laz") as reader:
        after = reader.query()
    np.testing.assert_array_equal(_sorted_records(after), _sorted_records(before))


def test_las_to_copc_keeps_the_scale_and_the_offset(tmp_path):
    _write_las(tmp_path / "cloud.las", _reef_surface(100))

    las_to_copc(tmp_path / "cloud.las", tmp_path / "cloud.copc.laz")

    before = laspy.read(tmp_path / "cloud.las")
    with laspy.CopcReader.open(tmp_path / "cloud.copc.laz") as reader:
        np.testing.assert_array_equal(reader.header.scales, before.header.scales)
        np.testing.assert_array_equal(reader.header.offsets, before.header.offsets)
        np.testing.assert_allclose(reader.header.mins, before.header.mins)
        np.testing.assert_allclose(reader.header.maxs, before.header.maxs)


def test_the_root_node_has_fewer_points_than_the_cloud(tmp_path):
    # A browser shows the root first. It must not load the full cloud at the start.
    _write_las(tmp_path / "cloud.las", _reef_surface(100_000))

    las_to_copc(tmp_path / "cloud.las", tmp_path / "cloud.copc.laz")

    with laspy.CopcReader.open(tmp_path / "cloud.copc.laz") as reader:
        root = reader.query(level=0)
        assert 0 < len(root) < 100_000 / 2


def test_each_point_is_in_the_cube_of_its_node(tmp_path):
    _write_las(tmp_path / "cloud.las", _reef_surface(20_000))

    las_to_copc(tmp_path / "cloud.las", tmp_path / "cloud.copc.laz")

    reader = copclib.FileReader(str(tmp_path / "cloud.copc.laz"))
    info = reader.copc_config.copc_info
    corner = np.array([info.center_x, info.center_y, info.center_z]) - info.halfsize
    step = 0.0001
    assert reader.GetMaxDepth() > 0
    for node in reader.GetAllNodes():
        edge = 2 * info.halfsize / 2**node.key.d
        low = corner + edge * np.array([node.key.x, node.key.y, node.key.z])
        points = reader.GetPoints(node)
        xyz = np.column_stack([points.x, points.y, points.z])
        assert (xyz >= low - step).all() and (xyz <= low + edge + step).all(), node.key


def test_each_node_has_its_parent_in_the_hierarchy(tmp_path):
    # A COPC reader goes down from the root. It does not find a node without a parent.
    _write_las(tmp_path / "cloud.las", _reef_surface(20_000))

    las_to_copc(tmp_path / "cloud.las", tmp_path / "cloud.copc.laz")

    reader = copclib.FileReader(str(tmp_path / "cloud.copc.laz"))
    keys = {(n.key.d, n.key.x, n.key.y, n.key.z) for n in reader.GetAllNodes()}
    assert (0, 0, 0, 0) in keys
    for d, x, y, z in keys:
        if d > 0:
            assert (d - 1, x // 2, y // 2, z // 2) in keys


def test_points_at_the_same_position_stay_in_the_cloud(tmp_path):
    xyz = np.repeat(np.array([[1.0, 2.0, 3.0], [4.0, 5.0, 6.0]]), 500, axis=0)
    _write_las(tmp_path / "cloud.las", xyz)

    las_to_copc(tmp_path / "cloud.las", tmp_path / "cloud.copc.laz")

    with laspy.CopcReader.open(tmp_path / "cloud.copc.laz") as reader:
        assert len(reader.query()) == 1000


def test_las_to_copc_refuses_an_empty_cloud(tmp_path):
    _write_las(tmp_path / "cloud.las", np.zeros((0, 3)))

    with pytest.raises(ValueError, match="no points"):
        las_to_copc(tmp_path / "cloud.las", tmp_path / "cloud.copc.laz")
