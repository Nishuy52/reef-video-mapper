"""Cut flat Virtual Views from an equirectangular 360° Recording."""

import math
from dataclasses import dataclass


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
    return (
        f"v360=input=e:output=flat:yaw={view.yaw}:pitch={view.pitch}:roll=0"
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
