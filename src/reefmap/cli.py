"""The reefmap command."""

import argparse
from collections.abc import Sequence
from pathlib import Path

from reefmap import __version__
from reefmap.copc import las_to_copc
from reefmap.las import ply_to_las
from reefmap.recording_segments import find_usable_segments, write_segments_json
from reefmap.survey_cloud import DEFAULT_MAPPING, DEFAULT_SEGMENTATION, make_survey_cloud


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

    survey_cloud = subcommands.add_parser(
        "survey-cloud", help="Make a Survey Cloud from the Recordings of one Survey."
    )
    survey_cloud.add_argument(
        "recordings", type=Path, nargs="+", help="the Recordings, in the sequence of the Survey"
    )
    survey_cloud.add_argument(
        "--camera-profile", required=True, help="the DeepReefMap camera profile"
    )
    survey_cloud.add_argument("--out", type=Path, required=True, help="the output directory")
    survey_cloud.add_argument(
        "--mapping", default=DEFAULT_MAPPING, help="the DeepReefMap mapping backend"
    )
    survey_cloud.add_argument(
        "--segmentation",
        default=DEFAULT_SEGMENTATION,
        help="the DeepReefMap segmentation model",
    )
    survey_cloud.add_argument("--begin", type=float, help="the begin time in seconds")
    survey_cloud.add_argument("--end", type=float, help="the end time in seconds")
    export_copc = subcommands.add_parser(
        "export-copc", help="Write a LAS point cloud as a COPC file for a browser viewer."
    )
    export_copc.add_argument("las", type=Path, help="the LAS file")
    export_copc.add_argument("copc", type=Path, help="the COPC file to write, *.copc.laz")

    segments = subcommands.add_parser(
        "usable-segments", help="Find the Usable Segments of one Recording."
    )
    segments.add_argument("recording", type=Path, help="the Recording")
    segments.add_argument("--out", type=Path, required=True, help="the JSON file to write")
    segments.add_argument(
        "--sample-fps", type=float, default=2.0, help="the sampled frames in each second"
    )
    segments.add_argument(
        "--min-length", type=float, default=30.0, help="the minimum segment length in seconds"
    )
    segments.add_argument(
        "--max-gap", type=float, default=5.0, help="the maximum gap in a segment in seconds"
    )

    args = parser.parse_args(argv)
    if args.subcommand == "export-las":
        ply_to_las(args.ply, args.las)
    elif args.subcommand == "survey-cloud":
        las_path = make_survey_cloud(
            args.recordings,
            camera_profile=args.camera_profile,
            out_dir=args.out,
            mapping=args.mapping,
            begin=args.begin,
            end=args.end,
            segmentation=args.segmentation,
        )
        print(las_path)
    elif args.subcommand == "usable-segments":
        result = find_usable_segments(
            args.recording,
            sample_fps=args.sample_fps,
            min_length=args.min_length,
            max_gap=args.max_gap,
        )
        write_segments_json(result, args.out)
        for begin, end in result.segments:
            print(f"{begin:.1f} {end:.1f}")
    elif args.subcommand == "export-copc":
        las_to_copc(args.las, args.copc)
