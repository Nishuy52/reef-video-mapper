"""Find the Usable Segments of one Recording file."""

import json
from dataclasses import asdict, dataclass
from pathlib import Path

import imageio_ffmpeg
import numpy as np

from reefmap.frames import FrameLabel, FrameScore, Thresholds, classify_frame, score_frame
from reefmap.segments import usable_segments

# ffmpeg makes the sampled frames this wide. The height keeps the aspect ratio.
_SAMPLE_WIDTH = 320


@dataclass(frozen=True)
class SampledFrame:
    """The scores and the label of one sampled frame."""

    time: float
    label: FrameLabel
    score: FrameScore


@dataclass(frozen=True)
class RecordingSegments:
    """The Usable Segments of a Recording and the sampled frames that gave them."""

    recording: Path
    sample_fps: float
    segments: list[tuple[float, float]]
    frames: list[SampledFrame]


def find_usable_segments(
    recording: Path,
    sample_fps: float = 2.0,
    min_length: float = 30.0,
    max_gap: float = 5.0,
    thresholds: Thresholds | None = None,
) -> RecordingSegments:
    """Sample the Recording, score each sampled frame and join the usable frames."""
    frames = []
    for index, frame in enumerate(_sample(recording, sample_fps)):
        score = score_frame(frame)
        frames.append(SampledFrame(index / sample_fps, classify_frame(score, thresholds), score))
    segments = usable_segments(
        [frame.time for frame in frames],
        [frame.label for frame in frames],
        min_length=min_length,
        max_gap=max_gap,
    )
    return RecordingSegments(recording, sample_fps, segments, frames)


def write_segments_json(result: RecordingSegments, path: Path) -> None:
    """Write the Usable Segments and the frame scores as JSON."""
    data = {
        "recording": str(result.recording),
        "sample_fps": result.sample_fps,
        "segments": [{"begin": begin, "end": end} for begin, end in result.segments],
        "frames": [
            {"time": frame.time, "label": frame.label.value, **asdict(frame.score)}
            for frame in result.frames
        ],
    }
    path.write_text(json.dumps(data, indent=2) + "\n")


def _sample(recording: Path, sample_fps: float):
    reader = imageio_ffmpeg.read_frames(
        str(recording),
        pix_fmt="rgb24",
        output_params=["-vf", f"fps={sample_fps},scale={_SAMPLE_WIDTH}:-2"],
    )
    meta = next(reader)
    width, height = meta["size"]
    for data in reader:
        yield np.frombuffer(data, dtype=np.uint8).reshape(height, width, 3)
