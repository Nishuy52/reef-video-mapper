"""Tests for the up direction of a Survey Cloud."""

import numpy as np
import pytest

from reefmap.level import UpSource, find_up, rotation_to_up


def _rotation(axis, degrees):
    axis = np.asarray(axis, dtype=float) / np.linalg.norm(axis)
    angle = np.radians(degrees)
    k = np.array([[0, -axis[2], axis[1]], [axis[2], 0, -axis[0]], [-axis[1], axis[0], 0]])
    return np.eye(3) + np.sin(angle) * k + (1 - np.cos(angle)) * k @ k


def _strip(count=4000, seed=0):
    """Make a long, narrow reef strip on the plane z = 0, as a Survey along a line gives."""
    rng = np.random.default_rng(seed)
    x = rng.uniform(0.0, 20.0, count)
    y = rng.uniform(-1.0, 1.0, count)
    z = 0.2 * np.sin(2.0 * x) * np.cos(3.0 * y)
    return np.column_stack([x, y, z])


def _cameras(count=200, height=1.0):
    x = np.linspace(0.0, 20.0, count)
    return np.column_stack([x, np.zeros(count), np.full(count, height)])


def _looking_around_rotations(count=200, seed=1):
    """Give camera rotations of a diver who looks in many directions."""
    rng = np.random.default_rng(seed)
    return np.stack([_rotation(rng.normal(size=3), rng.uniform(0, 180)) for _ in range(count)])


def test_find_up_uses_gravity_also_when_the_camera_looks_around():
    world = _rotation([1.0, 2.0, 0.5], 70)  # The reconstruction has a random orientation.
    rotations = _looking_around_rotations()
    down_in_world = np.array([0.0, 0.0, -1.0])
    # The gravity sensor gives the down direction in the coordinates of each camera.
    gravity = np.einsum("nji,j->ni", rotations, down_in_world)
    points = _strip() @ world.T
    cameras = _cameras() @ world.T

    up = find_up(points, cameras, world @ rotations, gravity)

    assert up.source is UpSource.GRAVITY
    np.testing.assert_allclose(up.direction, world @ [0.0, 0.0, 1.0], atol=1e-6)


def test_find_up_ignores_noise_in_the_gravity_values():
    rotations = _looking_around_rotations()
    rng = np.random.default_rng(2)
    gravity = np.einsum("nji,j->ni", rotations, [0.0, 0.0, -1.0]) + rng.normal(0, 0.2, (200, 3))

    up = find_up(_strip(), _cameras(), rotations, gravity)

    assert up.source is UpSource.GRAVITY
    assert np.degrees(np.arccos(up.direction @ [0.0, 0.0, 1.0])) < 3.0


def test_find_up_uses_the_reef_and_the_cameras_without_gravity():
    world = _rotation([0.3, -1.0, 2.0], 125)
    points = _strip() @ world.T
    cameras = _cameras() @ world.T

    up = find_up(points, cameras, None, None)

    assert up.source is UpSource.GEOMETRY
    assert np.degrees(np.arccos(up.direction @ (world @ [0.0, 0.0, 1.0]))) < 5.0


def test_find_up_puts_the_cameras_above_the_reef_without_gravity():
    # The cameras are below the plane z = 0 in the reconstruction, so up is -z.
    up = find_up(_strip(), _cameras(height=-1.5), None, None)

    assert up.direction @ [0.0, 0.0, 1.0] < -0.99


def test_find_up_does_not_use_gravity_that_changes_direction_too_much():
    # Random gravity values do not agree on one direction. The sensor values are then not
    # correct, for example if the gravity values and the frames do not start at the same time.
    rotations = _looking_around_rotations()
    gravity = np.random.default_rng(3).normal(size=(200, 3))

    up = find_up(_strip(), _cameras(), rotations, gravity)

    assert up.source is UpSource.GEOMETRY


def test_rotation_to_up_turns_the_up_direction_to_z():
    up = np.array([0.105, -0.738, -0.666])
    up /= np.linalg.norm(up)

    rotation = rotation_to_up(up)

    np.testing.assert_allclose(rotation @ up, [0.0, 0.0, 1.0], atol=1e-9)
    np.testing.assert_allclose(rotation @ rotation.T, np.eye(3), atol=1e-9)
    assert np.linalg.det(rotation) == pytest.approx(1.0)


def test_rotation_to_up_turns_down_to_up():
    rotation = rotation_to_up(np.array([0.0, 0.0, -1.0]))

    np.testing.assert_allclose(rotation @ [0.0, 0.0, -1.0], [0.0, 0.0, 1.0], atol=1e-9)
    assert np.linalg.det(rotation) == pytest.approx(1.0)


def test_find_up_without_gravity_on_a_strip_that_is_almost_as_wide_as_it_is_rough():
    # The plane of a very narrow, rough strip is not clear.
    # The cameras above the strip give the up direction.
    points = _strip()
    points[:, 1] *= 0.15
    points[:, 2] *= 1.5

    up = find_up(points, _cameras(), None, None)

    assert up.source is UpSource.GEOMETRY
    assert np.degrees(np.arccos(up.direction @ [0.0, 0.0, 1.0])) < 10.0


def test_find_up_without_gravity_uses_the_plane_if_the_cameras_are_on_the_line_of_the_strip():
    # The cameras are on the plane, on the line of the strip, so they give no direction across it.
    cameras = _cameras(height=0.0)

    up = find_up(_strip(), cameras, None, None)

    assert abs(up.direction @ [0.0, 0.0, 1.0]) > 0.99


def test_find_up_refuses_gravity_values_for_a_different_number_of_frames():
    rotations = _looking_around_rotations(count=200)

    with pytest.raises(ValueError, match="200 camera rotations but 150 gravity values"):
        find_up(_strip(), _cameras(), rotations, np.tile([0.0, 0.0, -1.0], (150, 1)))
