"""Find the up direction of a Survey Cloud, and turn the cloud so that up is +z.

DeepReefMap gives the cloud in the coordinates of the first camera. These coordinates have no
relation to gravity, so a viewer shows the reef at an angle. A robot also must have a level cloud.

The best source of the up direction is the gravity sensor of the Source Camera. It measures
gravity in the coordinates of the camera, in all directions that the camera looks. The camera
poses turn these values into the coordinates of the cloud.

Some Recordings have no gravity values, for example an Insta360 export. Then the plane of the
reef and the positions of the cameras give the up direction. The diver is above the reef, also
when the camera looks around. This estimate is not correct on a wall or a steep slope.
"""

from dataclasses import dataclass
from enum import Enum

import numpy as np

# The mean of the unit gravity vectors in the cloud coordinates must have this length. A shorter
# mean shows that the vectors do not agree. For example, the gravity values and the frames do
# not start at the same time.
_MIN_GRAVITY_AGREEMENT = 0.7
# The plane of the reef is clear only if the cloud is this many times wider than it is rough.
_MIN_PLANE_RATIO = 1.5
# The normal of the plane and the direction to the cameras must have an angle of 45° or less.
_MIN_NORMAL_AGREEMENT = np.cos(np.radians(45.0))
# Use a sample of a maximum of this number of points to find the plane.
_MAX_PLANE_POINTS = 200_000


class UpSource(str, Enum):
    """The data that gave the up direction."""

    GRAVITY = "gravity"
    GEOMETRY = "geometry"


@dataclass(frozen=True)
class UpDirection:
    direction: np.ndarray
    source: UpSource


def find_up(
    points: np.ndarray,
    camera_positions: np.ndarray,
    camera_rotations: np.ndarray | None,
    gravity: np.ndarray | None,
) -> UpDirection:
    """Find the up direction in the coordinates of the cloud.

    camera_rotations are the N rotations from camera to cloud coordinates. gravity are the N
    down directions in camera coordinates.
    """
    if camera_rotations is not None and gravity is not None:
        if gravity.shape != (len(camera_rotations), 3):
            raise ValueError(
                f"there are {len(camera_rotations)} camera rotations "
                f"but {len(gravity)} gravity values"
            )
        up = _up_from_gravity(camera_rotations, gravity)
        if up is not None:
            return UpDirection(up, UpSource.GRAVITY)
    return UpDirection(_up_from_geometry(points, camera_positions), UpSource.GEOMETRY)


def rotation_to_up(up: np.ndarray) -> np.ndarray:
    """Give the smallest rotation that turns the unit vector up to +z."""
    target = np.array([0.0, 0.0, 1.0])
    axis = np.cross(up, target)
    sine, cosine = np.linalg.norm(axis), float(up @ target)
    if sine < 1e-12:
        if cosine > 0:
            return np.eye(3)
        return np.diag([1.0, -1.0, -1.0])  # A half turn around x.
    k = _skew(axis / sine)
    return np.eye(3) + sine * k + (1 - cosine) * k @ k


def _up_from_gravity(rotations: np.ndarray, gravity: np.ndarray) -> np.ndarray | None:
    lengths = np.linalg.norm(gravity, axis=1, keepdims=True)
    valid = (lengths[:, 0] > 1e-6) & np.isfinite(lengths[:, 0])
    if not valid.any():
        return None
    unit = gravity[valid] / lengths[valid]
    down = np.einsum("nij,nj->ni", rotations[valid], unit).mean(axis=0)
    if np.linalg.norm(down) < _MIN_GRAVITY_AGREEMENT:
        return None
    return -down / np.linalg.norm(down)


def _up_from_geometry(points: np.ndarray, camera_positions: np.ndarray) -> np.ndarray:
    step = max(1, len(points) // _MAX_PLANE_POINTS)
    sample = points[::step].astype(np.float64)
    center = sample.mean(axis=0)
    _, spread, axes = np.linalg.svd(sample - center, full_matrices=False)
    # The cameras are above the line of the reef. Use the direction to the cameras, without the
    # part along the line.
    to_cameras = camera_positions.mean(axis=0) - center
    across = to_cameras - (to_cameras @ axes[0]) * axes[0]
    normal = axes[2] if axes[2] @ across >= 0 else -axes[2]
    if np.linalg.norm(across) < 1e-9:
        # The cameras are on the line of the reef, so they do not show a side. Use the plane.
        return normal
    across /= np.linalg.norm(across)
    # The normal of the plane is more accurate. But on a narrow strip, the plane can be a wall
    # along the strip. Use the normal only if the plane is clear and the cameras are above it.
    if spread[1] >= _MIN_PLANE_RATIO * spread[2] and normal @ across >= _MIN_NORMAL_AGREEMENT:
        return normal
    return across


def _skew(vector: np.ndarray) -> np.ndarray:
    x, y, z = vector
    return np.array([[0.0, -z, y], [z, 0.0, -x], [-y, x, 0.0]])
