"""Write small binary PLY files for the tests, in the DeepReefMap layout."""

from pathlib import Path

import numpy as np

_PLY_TYPES = {
    np.dtype("float32"): "float",
    np.dtype("uint8"): "uchar",
    np.dtype("int32"): "int",
}


def write_binary_ply(path: Path, fields: dict[str, np.ndarray]) -> None:
    count = len(next(iter(fields.values())))
    header = ["ply", "format binary_little_endian 1.0", f"element vertex {count}"]
    header += [f"property {_PLY_TYPES[values.dtype]} {name}" for name, values in fields.items()]
    header.append("end_header")
    dtype = np.dtype([(name, values.dtype.newbyteorder("<")) for name, values in fields.items()])
    vertices = np.empty(count, dtype=dtype)
    for name, values in fields.items():
        vertices[name] = values
    with open(path, "wb") as file:
        file.write(("\n".join(header) + "\n").encode("ascii"))
        file.write(vertices.tobytes())
