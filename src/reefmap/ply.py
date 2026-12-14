"""Read the binary PLY point clouds that DeepReefMap writes."""

from pathlib import Path

import numpy as np

_NUMPY_TYPES = {
    "char": "i1",
    "uchar": "u1",
    "short": "i2",
    "ushort": "u2",
    "int": "i4",
    "uint": "u4",
    "float": "f4",
    "double": "f8",
    "int8": "i1",
    "uint8": "u1",
    "int16": "i2",
    "uint16": "u2",
    "int32": "i4",
    "uint32": "u4",
    "float32": "f4",
    "float64": "f8",
}


def read_ply(path: Path) -> np.ndarray:
    """Give the vertices of a binary little-endian PLY file as a structured array."""
    with open(path, "rb") as file:
        if file.readline().strip() != b"ply":
            raise ValueError(f"{path} is not a PLY file")
        count = 0
        fields: list[tuple[str, str]] = []
        while True:
            line = file.readline()
            if not line:
                raise ValueError(f"{path} has no end_header line")
            words = line.decode("ascii").split()
            if not words or words[0] == "comment":
                continue
            if words[0] == "format" and words[1] != "binary_little_endian":
                raise ValueError(f"{path} must be binary_little_endian, not {words[1]}")
            if words[:2] == ["element", "vertex"]:
                count = int(words[2])
            elif words[0] == "element":
                raise ValueError(f"{path} has the element {words[1]}, which is not supported")
            elif words[0] == "property":
                if words[1] == "list":
                    raise ValueError(f"{path} has a list property, which is not supported")
                fields.append((words[2], "<" + _NUMPY_TYPES[words[1]]))
            elif words[0] == "end_header":
                break
        vertices = np.fromfile(file, dtype=np.dtype(fields), count=count)
    if len(vertices) != count:
        raise ValueError(f"{path} has only {len(vertices)} of {count} vertices")
    return vertices
