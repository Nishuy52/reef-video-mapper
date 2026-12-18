"""Make a Survey Cloud from the Recordings of one Survey with DeepReefMap."""

import json
import subprocess
from collections.abc import Callable, Sequence
from pathlib import Path

import numpy as np

from reefmap.las import ply_to_las
from reefmap.level import UpDirection, find_up, rotation_to_up

# LingBot-Map has an Apache-2.0 licence and it operates on long Recordings.
DEFAULT_MAPPING = "lingbot_map"
# This SegFormer model has an Apache-2.0 licence and the 39 Coralscapes V2 classes. The DeepReefMap
# default uses the gated DINOv3 backbone. It operates only with a Hugging Face login and an
# accepted licence.
DEFAULT_SEGMENTATION = "coralscapesv2-segformer-b5"

Runner = Callable[..., object]


def reconstruct_command(
    recordings: Sequence[Path],
    camera_profile: str,
    out_dir: Path,
    mapping: str = DEFAULT_MAPPING,
    begin: float | None = None,
    end: float | None = None,
    segmentation: str = DEFAULT_SEGMENTATION,
) -> list[str]:
    """Give the DeepReefMap command that reconstructs the Recordings."""
    for recording in recordings:
        if "," in str(recording):
            raise ValueError(f"the path {recording} has a comma, which DeepReefMap does not accept")
    command = [
        "deepreefmap",
        "reconstruct",
        "--videos",
        ",".join(str(recording) for recording in recordings),
        "--camera-profile",
        camera_profile,
        "--mapping",
        mapping,
        "--segmentation",
        segmentation,
        "--out",
        str(out_dir / "deepreefmap"),
        "--no-viser",
    ]
    if begin is not None:
        command += ["--begin", str(begin)]
    if end is not None:
        command += ["--end", str(end)]
    return command


def make_survey_cloud(
    recordings: Sequence[Path],
    camera_profile: str,
    out_dir: Path,
    mapping: str = DEFAULT_MAPPING,
    begin: float | None = None,
    end: float | None = None,
    segmentation: str = DEFAULT_SEGMENTATION,
    run: Runner = subprocess.run,
) -> Path:
    """Reconstruct the Recordings. Make the cloud level, and write it as a LAS file."""
    for recording in recordings:
        if not recording.is_file():
            raise FileNotFoundError(f"the Recording {recording} does not exist")
    out_dir.mkdir(parents=True, exist_ok=True)
    command = reconstruct_command(
        recordings,
        camera_profile,
        out_dir,
        mapping=mapping,
        begin=begin,
        end=end,
        segmentation=segmentation,
    )
    run(command, check=True)
    ply_path = out_dir / "deepreefmap" / "semantic_reference_cloud.ply"
    if not ply_path.is_file():
        raise FileNotFoundError(f"DeepReefMap did not write {ply_path}")
    mapping_path = out_dir / "deepreefmap" / "mapping_outputs.npz"
    if not mapping_path.is_file():
        raise FileNotFoundError(f"DeepReefMap did not write {mapping_path}")

    found: list[UpDirection] = []

    def make_level(xyz: np.ndarray) -> np.ndarray:
        up = _find_up(xyz, mapping_path)
        found.append(up)
        return xyz @ rotation_to_up(up.direction).T

    las_path = out_dir / "survey_cloud.las"
    ply_to_las(ply_path, las_path, transform=make_level)
    _write_report(out_dir / "survey_cloud.json", found[0])
    return las_path


def _find_up(xyz: np.ndarray, mapping_path: Path) -> UpDirection:
    with np.load(mapping_path) as outputs:
        poses = outputs["poses_w_c"]
        gravity = outputs["gravity_vectors"] if "gravity_vectors" in outputs.files else None
    if gravity is not None and gravity.size == 0:
        gravity = None
    return find_up(xyz, poses[:, :3, 3], poses[:, :3, :3], gravity)


def _write_report(path: Path, up: UpDirection) -> None:
    """Write how the stage made the cloud level. A robot can then also change the camera poses."""
    report = {
        "up_source": up.source.value,
        # The up direction in the DeepReefMap coordinates, and the rotation that turns it to +z.
        "up_direction": up.direction.tolist(),
        "rotation": rotation_to_up(up.direction).tolist(),
    }
    path.write_text(json.dumps(report, indent=2) + "\n")
