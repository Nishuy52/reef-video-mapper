"""Scores that tell if a frame of a Recording shows the Site clearly."""

from dataclasses import dataclass

import numpy as np

# The frame is made smaller to approximately this width before the scores.
_WORK_WIDTH = 320


@dataclass(frozen=True)
class FrameScore:
    """The scores of one frame."""

    texture: float
    """Mean absolute brightness change between adjacent pixels. Open water is low."""
    sharpness: float
    """Variance of the Laplacian of the brightness. Blur is low."""
    sand_fraction: float
    """Fraction of bright pixels with little colour. Sand is high."""


@dataclass(frozen=True)
class Thresholds:
    """The limits that classify a frame. The values are first estimates."""

    min_texture: float = 4.0
    min_sharpness: float = 50.0
    max_sand_fraction: float = 0.6


def score_frame(frame: np.ndarray) -> FrameScore:
    """Give the scores of one RGB frame (height, width, 3) of 8-bit values."""
    rgb = _shrink(frame.astype(np.float64))
    gray = rgb @ np.array([0.299, 0.587, 0.114])

    texture = float(np.abs(np.diff(gray, axis=0)).mean() + np.abs(np.diff(gray, axis=1)).mean())
    laplacian = (
        4 * gray[1:-1, 1:-1] - gray[:-2, 1:-1] - gray[2:, 1:-1] - gray[1:-1, :-2] - gray[1:-1, 2:]
    )
    sharpness = float(laplacian.var())

    high = rgb.max(axis=2)
    low = rgb.min(axis=2)
    saturation = np.where(high > 0, (high - low) / np.maximum(high, 1), 0.0)
    sand = (high / 255 > 0.55) & (saturation < 0.35)
    return FrameScore(texture, sharpness, float(sand.mean()))


def classify_frame(score: FrameScore, thresholds: Thresholds | None = None) -> str:
    """Give "usable", "open_water", "sand" or "blur" for the scores of a frame."""
    limits = thresholds or Thresholds()
    if score.texture < limits.min_texture:
        return "open_water"
    if score.sand_fraction > limits.max_sand_fraction:
        return "sand"
    if score.sharpness < limits.min_sharpness:
        return "blur"
    return "usable"


def _shrink(rgb: np.ndarray) -> np.ndarray:
    factor = max(1, rgb.shape[1] // _WORK_WIDTH)
    height = rgb.shape[0] // factor * factor
    width = rgb.shape[1] // factor * factor
    blocks = rgb[:height, :width].reshape(height // factor, factor, width // factor, factor, 3)
    return blocks.mean(axis=(1, 3))
