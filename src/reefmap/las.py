"""Write DeepReefMap point clouds as LAS files, the file type of LiDAR scanners."""

from collections.abc import Callable
from pathlib import Path

import laspy
import numpy as np

from reefmap.ply import read_ply

# LAS class codes 64 to 255 are for users. The coral label n gets the code 64 + n.
# For this reason, a robot does not read a coral label as a standard code, for example 2 (ground).
FIRST_CLASS_CODE = 64
_LAST_CLASS_CODE = 255

# The LAS file keeps each position as an integer number of 0.1 mm.
_SCALE = 0.0001
# A LAS position is a signed 32-bit integer.
_MAX_STEPS = 2**31 - 1


def ply_to_las(
    ply_path: Path,
    las_path: Path,
    transform: Callable[[np.ndarray], np.ndarray] | None = None,
) -> None:
    """Write the points of a DeepReefMap PLY file to a LAS 1.4 file.

    If you give transform, it changes the N x 3 positions before they go into the LAS file.
    """
    vertices = read_ply(ply_path)
    xyz = np.column_stack([vertices["x"], vertices["y"], vertices["z"]]).astype(np.float64)
    if transform is not None:
        xyz = transform(xyz)
    _check_positions(xyz)

    header = laspy.LasHeader(point_format=7, version="1.4")
    header.scales = np.array([_SCALE, _SCALE, _SCALE])
    header.offsets = np.floor(xyz.min(axis=0)) if len(xyz) else np.zeros(3)

    las = laspy.LasData(header)
    las.x, las.y, las.z = xyz[:, 0], xyz[:, 1], xyz[:, 2]
    # PLY colours have 8 bits. LAS colours have 16 bits, so multiply by 257 (255 * 257 = 65535).
    las.red = vertices["red"].astype(np.uint16) * 257
    las.green = vertices["green"].astype(np.uint16) * 257
    las.blue = vertices["blue"].astype(np.uint16) * 257
    if "label" in vertices.dtype.names:
        las.classification = _class_codes(vertices["label"])
    las.write(las_path)


def _check_positions(xyz: np.ndarray) -> None:
    if not np.isfinite(xyz).all():
        raise ValueError("some positions are not finite numbers")
    if len(xyz) and (xyz.max(axis=0) - np.floor(xyz.min(axis=0))).max() / _SCALE > _MAX_STEPS:
        raise ValueError(
            f"the cloud is too wide for LAS: the maximum is {_MAX_STEPS * _SCALE:.0f} units"
        )


def _class_codes(labels: np.ndarray) -> np.ndarray:
    codes = labels.astype(np.int64) + FIRST_CLASS_CODE
    if len(codes) and (labels.min() < 0 or codes.max() > _LAST_CLASS_CODE):
        raise ValueError(
            f"each label must be 0 to {_LAST_CLASS_CODE - FIRST_CLASS_CODE}, "
            f"but the labels are {labels.min()} to {labels.max()}"
        )
    return codes.astype(np.uint8)
