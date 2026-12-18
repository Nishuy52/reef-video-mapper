"""Write LAS point clouds as COPC files, so that a browser can show them.

A COPC (Cloud Optimized Point Cloud) file is a LAZ file. It keeps the points in an octree. Each
node of the octree has a sample of the points in its cube. The root has a small sample of the
full cloud. Each child has a larger sample of a smaller cube. A viewer such as Potree reads only
the nodes that it shows, with HTTP range requests.
"""

from pathlib import Path

import copclib
import laspy
import numpy as np

# The root node divides its cube into a grid of this size in each axis, and keeps one point in
# each cell of the grid. Each level below the root has a grid with cells that are half the size.
_ROOT_CELLS_PER_AXIS = 128
# COPC files keep only the point formats 6, 7 and 8.
_COPC_POINT_FORMATS = (6, 7, 8)


def las_to_copc(las_path: Path, copc_path: Path) -> None:
    """Write the points of a LAS 1.4 file to a COPC file."""
    las = laspy.read(las_path)
    point_format = las.header.point_format
    if point_format.id not in _COPC_POINT_FORMATS:
        raise ValueError(
            f"COPC must have point format 6, 7 or 8, but the format is {point_format.id}"
        )
    if point_format.num_extra_bytes:
        raise ValueError("the LAS file has extra bytes, and this writer does not keep them")
    if len(las.points) == 0:
        raise ValueError("the LAS file has no points")

    xyz = np.column_stack([las.x, las.y, las.z]).astype(np.float64)
    scales = np.asarray(las.header.scales, dtype=np.float64)
    low, high = xyz.min(axis=0), xyz.max(axis=0)
    # The cube of the root starts at the lowest corner of the cloud. Its edge is the longest
    # side of the cloud. copclib calculates the node cubes in the same way.
    halfsize = max((high - low).max(), scales.max()) / 2
    origin = low
    center = origin + halfsize

    config = copclib.CopcConfigWriter(
        point_format.id,
        copclib.Vector3(*scales),
        copclib.Vector3(*las.header.offsets),
    )
    info = config.copc_info
    info.center_x, info.center_y, info.center_z = (float(value) for value in center)
    info.halfsize = float(halfsize)
    info.spacing = float(2 * halfsize / _ROOT_CELLS_PER_AXIS)
    config.las_header.min = copclib.Vector3(*low)
    config.las_header.max = copclib.Vector3(*high)

    writer = copclib.FileWriter(str(copc_path), config)
    try:
        records = las.points.array
        for key, indices in _octree_nodes(xyz, origin, 2 * halfsize, scales.min()):
            data = np.frombuffer(records[indices].tobytes(), dtype=np.int8)
            writer.AddNode(copclib.VoxelKey(*key), copclib.VectorChar(data))
    finally:
        writer.Close()


def _octree_nodes(xyz: np.ndarray, origin: np.ndarray, size: float, step: float):
    """Yield the (depth, x, y, z) key and the point indices of each node.

    Each point goes into one node. At each depth, the points that are not in a node yet go into
    the grid of that depth. The first point in each cell goes into the node at that depth. At
    the last depth, the grid cells are smaller than the LAS position step. For this reason, all
    the remaining points go into the nodes of the last depth, also points at the same position.
    """
    last_depth = max(0, int(np.ceil(np.log2(size / (_ROOT_CELLS_PER_AXIS * step)))))
    # Use a random sequence, so that the sample in each cell is not the first scan line.
    remaining = np.random.default_rng(0).permutation(len(xyz))
    relative = (xyz - origin) / size
    for depth in range(last_depth + 1):
        if remaining.size == 0:
            return
        nodes_per_axis = 2**depth
        if depth < last_depth:
            cells = _cell_indices(relative[remaining], nodes_per_axis * _ROOT_CELLS_PER_AXIS)
            _, first = np.unique(cells, axis=0, return_index=True)
            taken = np.zeros(remaining.size, dtype=bool)
            taken[first] = True
        else:
            taken = np.ones(remaining.size, dtype=bool)
        chosen = remaining[taken]
        remaining = remaining[~taken]

        keys = _cell_indices(relative[chosen], nodes_per_axis)
        order = np.lexsort(keys.T[::-1])
        keys, chosen = keys[order], chosen[order]
        starts = np.flatnonzero(np.r_[True, (np.diff(keys, axis=0) != 0).any(axis=1)])
        for start, end in zip(starts, np.r_[starts[1:], len(chosen)], strict=True):
            x, y, z = (int(value) for value in keys[start])
            yield (depth, x, y, z), chosen[start:end]


def _cell_indices(relative: np.ndarray, cells_per_axis: int) -> np.ndarray:
    cells = np.floor(relative * cells_per_axis).astype(np.int64)
    return np.clip(cells, 0, cells_per_axis - 1)
