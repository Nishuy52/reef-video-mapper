"""The reefmap command."""

import argparse
from collections.abc import Sequence
from pathlib import Path

from reefmap import __version__
from reefmap.copc import las_to_copc
from reefmap.las import ply_to_las


def main(argv: Sequence[str] | None = None) -> None:
    parser = argparse.ArgumentParser(
        prog="reefmap",
        description="Change Recordings from recreational dives into metric point clouds.",
    )
    parser.add_argument("--version", action="version", version=f"reefmap {__version__}")
    subcommands = parser.add_subparsers(dest="subcommand", required=True)

    export_las = subcommands.add_parser(
        "export-las", help="Write a DeepReefMap PLY point cloud as a LAS file."
    )
    export_las.add_argument("ply", type=Path, help="the PLY file from DeepReefMap")
    export_las.add_argument("las", type=Path, help="the LAS file to write")

    export_copc = subcommands.add_parser(
        "export-copc", help="Write a LAS point cloud as a COPC file for a browser viewer."
    )
    export_copc.add_argument("las", type=Path, help="the LAS file")
    export_copc.add_argument("copc", type=Path, help="the COPC file to write, *.copc.laz")

    args = parser.parse_args(argv)
    if args.subcommand == "export-las":
        ply_to_las(args.ply, args.las)
    elif args.subcommand == "export-copc":
        las_to_copc(args.las, args.copc)
