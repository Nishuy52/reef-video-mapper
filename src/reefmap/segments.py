"""Join the labels of sampled frames into the Usable Segments of a Recording."""

from collections.abc import Sequence

import numpy as np

from reefmap.frames import FrameLabel


def usable_segments(
    times: Sequence[float], labels: Sequence[FrameLabel], min_length: float, max_gap: float
) -> list[tuple[float, float]]:
    """Give the (begin, end) times in seconds of each Usable Segment.

    Each frame applies from its time to the time of the next frame. A gap of
    max_gap seconds or less does not cut a segment. A segment shorter than
    min_length seconds is removed.
    """
    if len(times) == 0:
        return []
    step = float(np.median(np.diff(times))) if len(times) > 1 else 0.0
    parts: list[tuple[float, float]] = []
    for time, label in zip(times, labels, strict=True):
        if label != FrameLabel.USABLE:
            continue
        end = time + step
        if parts and time - parts[-1][1] <= max_gap:
            parts[-1] = (parts[-1][0], end)
        else:
            parts.append((time, end))
    return [(begin, end) for begin, end in parts if end - begin >= min_length]
