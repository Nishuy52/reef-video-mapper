"""The reefmap command."""

import argparse
from collections.abc import Sequence

from reefmap import __version__


def main(argv: Sequence[str] | None = None) -> None:
    parser = argparse.ArgumentParser(
        prog="reefmap",
        description="Change Recordings from recreational dives into metric point clouds.",
    )
    parser.add_argument("--version", action="version", version=f"reefmap {__version__}")
    parser.parse_args(argv)
    # No subcommand exists yet. Show the usage and stop with an error.
    parser.error("give a subcommand")
