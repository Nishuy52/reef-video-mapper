"""Cut flat Virtual Views from an equirectangular 360° Recording."""

import json
import math
import subprocess
from collections.abc import Sequence
from dataclasses import dataclass
from pathlib import Path

import imageio_ffmpeg

# The name of the DeepReefMap camera profile for all Virtual Views of one cut.
PROFILE_NAME = "virtual_view"
# DeepReefMap changes each frame to 1376 x 768 pixels. A Virtual View of the same
# size does not change shape, so the camera profile stays correct.
DEFAULT_WIDTH = 1376
DEFAULT_HEIGHT = 768
DEFAULT_H_FOV = 90.0


@dataclass(frozen=True)
class ViewDirection:
    """The direction of a Virtual View in degrees. A negative pitch looks down."""

    yaw: int
    pitch: int

    @property
    def name(self) -> str:
        return f"yaw{self.yaw:03d}_pitch{self.pitch}"


# Divers look down at the reef, so the views look around at 30 degrees down and straight down.
DEFAULT_VIEWS = (
    ViewDirection(yaw=0, pitch=-30),
    ViewDirection(yaw=90, pitch=-30),
    ViewDirection(yaw=180, pitch=-30),
    ViewDirection(yaw=270, pitch=-30),
    ViewDirection(yaw=0, pitch=-90),
)


def vertical_fov(h_fov: float, width: int, height: int) -> float:
    """Give the vertical field of view in degrees of a pinhole camera."""
    return math.degrees(2 * math.atan(math.tan(math.radians(h_fov) / 2) * height / width))


def v360_filter(view: ViewDirection, h_fov: float, width: int, height: int) -> str:
    """Give the ffmpeg v360 filter that cuts one Virtual View."""
    v_fov = vertical_fov(h_fov, width, height)
    # ffmpeg accepts a yaw from -180 to 180 only. For example, 270 becomes -90.
    yaw = (view.yaw + 180) % 360 - 180
    return (
        f"v360=input=e:output=flat:yaw={yaw}:pitch={view.pitch}:roll=0"
        f":h_fov={h_fov}:v_fov={v_fov:.4f}:w={width}:h={height}"
    )


def pinhole_profile(name: str, h_fov: float, width: int, height: int) -> dict:
    """Give a DeepReefMap camera profile for a Virtual View. It has no lens distortion."""
    focal = width / 2 / math.tan(math.radians(h_fov) / 2)
    cx = (width - 1) / 2
    cy = (height - 1) / 2
    return {
        "name": name,
        "source": "reefmap_virtual_view",
        "distorted": {
            "model": "RADIAL",
            "params": {"fx": focal, "fy": focal, "cx": cx, "cy": cy, "k1": 0.0, "k2": 0.0},
        },
        "rectified_pinhole": {
            "image_size": [width, height],
            "K": [[focal, 0.0, cx], [0.0, focal, cy], [0.0, 0.0, 1.0]],
        },
    }


def cut_virtual_views(
    recording: Path,
    out_dir: Path,
    views: Sequence[ViewDirection] = DEFAULT_VIEWS,
    h_fov: float = DEFAULT_H_FOV,
    width: int = DEFAULT_WIDTH,
    height: int = DEFAULT_HEIGHT,
) -> list[Path]:
    """Write one Recording for each Virtual View, and the camera profile for them.

    ffmpeg reads the 360° Recording one time and writes all the views.
    DeepReefMap reads the profile from camera_profiles/ in its work directory.
    For this reason, the Survey Cloud stage must start in out_dir.
    """
    out_dir.mkdir(parents=True, exist_ok=True)
    paths = [out_dir / f"{recording.stem}_{view.name}.mp4" for view in views]
    split = f"[0:v]split={len(views)}" + "".join(f"[in{i}]" for i in range(len(views)))
    filters = [split] + [
        f"[in{i}]{v360_filter(view, h_fov, width, height)}[out{i}]" for i, view in enumerate(views)
    ]
    command = [
        imageio_ffmpeg.get_ffmpeg_exe(),
        "-loglevel",
        "error",
        "-y",
        "-i",
        str(recording),
        "-filter_complex",
        ";".join(filters),
    ]
    for i, path in enumerate(paths):
        command += ["-map", f"[out{i}]", "-c:v", "libx264", "-preset", "veryfast"]
        command += ["-crf", "18", "-an", str(path)]
    subprocess.run(command, check=True)

    profile_dir = out_dir / "camera_profiles"
    profile_dir.mkdir(exist_ok=True)
    profile = pinhole_profile(PROFILE_NAME, h_fov, width, height)
    (profile_dir / f"{PROFILE_NAME}.json").write_text(json.dumps(profile, indent=2) + "\n")
    return paths
