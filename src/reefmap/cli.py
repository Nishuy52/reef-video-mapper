"""The reefmap command."""

import argparse
from collections.abc import Sequence
from pathlib import Path

from reefmap import __version__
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

    args = parser.parse_args(argv)
    if args.subcommand == "export-las":
        ply_to_las(args.ply, args.las)
