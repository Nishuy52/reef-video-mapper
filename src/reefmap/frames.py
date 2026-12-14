"""Scores that tell if a frame of a Recording shows the Site clearly."""

from dataclasses import dataclass
from enum import Enum

import numpy as np

# The frame is made smaller to approximately this width before the scores.
_WORK_WIDTH = 320
# The texture uses a frame that is this many times smaller again. At this scale,
# small particles in the water become a mean value, but reef structure stays.
_COARSE_FACTOR = 8


class FrameLabel(str, Enum):
    """What a frame shows."""

    USABLE = "usable"
    OPEN_WATER = "open_water"
    SAND = "sand"
    BLUR = "blur"


@dataclass(frozen=True)
class FrameScore:
    """The scores of one frame. No score changes with the brightness or the contrast."""

    texture: float
    """Brightness change at a coarse scale, divided by the mean brightness. Open water is low."""
    sharpness: float
    """Mean absolute Laplacian, divided by the mean absolute gradient. Blur is low."""
    sand_fraction: float
    """Fraction of bright pixels with little colour. Sand and bleached coral are high."""


@dataclass(frozen=True)
class Thresholds:
    """The limits that classify a frame. The values are first estimates."""

    min_texture: float = 0.09
    min_sharpness: float = 1.0
    max_sand_fraction: float = 0.6
    max_sand_texture: float = 0.05


def score_frame(frame: np.ndarray) -> FrameScore:
    """Give the scores of one RGB frame (height, width, 3) of 8-bit values."""
    rgb = _shrink(frame.astype(np.float64), max(1, frame.shape[1] // _WORK_WIDTH))
    gray = rgb @ np.array([0.299, 0.587, 0.114])
    brightness = gray.mean() + 1.0

    coarse = _shrink(gray[..., None], _COARSE_FACTOR)[..., 0]
    texture = _mean_gradient(coarse) / brightness

    laplacian = (
        4 * gray[1:-1, 1:-1] - gray[:-2, 1:-1] - gray[2:, 1:-1] - gray[1:-1, :-2] - gray[1:-1, 2:]
    )
    sharpness = np.abs(laplacian).mean() / (_mean_gradient(gray) + 1e-6)

    high = rgb.max(axis=2)
    low = rgb.min(axis=2)
    saturation = np.where(high > 0, (high - low) / np.maximum(high, 1), 0.0)
    sand = (high / 255 > 0.55) & (saturation < 0.35)
    return FrameScore(float(texture), float(sharpness), float(sand.mean()))


def classify_frame(score: FrameScore, thresholds: Thresholds | None = None) -> FrameLabel:
    """Give the label for the scores of a frame."""
    limits = thresholds or Thresholds()
    # Sand is bright, grey and flat. Bleached coral is bright and grey, but it has structure.
    if score.sand_fraction > limits.max_sand_fraction and score.texture < limits.max_sand_texture:
        return FrameLabel.SAND
    if score.texture < limits.min_texture:
        return FrameLabel.OPEN_WATER
    if score.sharpness < limits.min_sharpness:
        return FrameLabel.BLUR
    return FrameLabel.USABLE


def _mean_gradient(gray: np.ndarray) -> float:
    return float(np.abs(np.diff(gray, axis=0)).mean() + np.abs(np.diff(gray, axis=1)).mean())


def _shrink(values: np.ndarray, factor: int) -> np.ndarray:
    height = values.shape[0] // factor * factor
    width = values.shape[1] // factor * factor
    blocks = values[:height, :width].reshape(
        height // factor, factor, width // factor, factor, values.shape[2]
    )
    return blocks.mean(axis=(1, 3))
