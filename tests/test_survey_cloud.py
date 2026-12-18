"""Tests for the Survey Cloud stage."""

import json
from pathlib import Path

import laspy
import numpy as np
import pytest
from ply_files import write_binary_ply

from reefmap.survey_cloud import make_survey_cloud, reconstruct_command


def _write_mapping_outputs(deepreefmap_dir, gravity=True):
    """Write the camera poses and the gravity values of 20 frames that look straight down."""
    poses = np.tile(np.eye(4), (20, 1, 1))
    poses[:, :3, :3] = np.diag([1.0, -1.0, -1.0])  # The camera z axis points down.
    poses[:, 0, 3] = np.linspace(0.0, 10.0, 20)
    poses[:, 2, 3] = 2.0
    down_in_camera = np.tile([0.0, 0.0, 1.0], (20, 1))
    arrays = {"poses_w_c": poses}
    if gravity is not None:
        # DeepReefMap keeps an empty array if the Recording has no gravity values.
        arrays["gravity_vectors"] = down_in_camera if gravity else np.zeros((0, 3))
    np.savez(deepreefmap_dir / "mapping_outputs.npz", **arrays)


def test_reconstruct_command_gives_the_recordings_in_sequence(tmp_path):
    command = reconstruct_command(
        [Path("a.MP4"), Path("b.MP4")], camera_profile="gopro_hero_10", out_dir=tmp_path
    )

    assert command[:2] == ["deepreefmap", "reconstruct"]
    assert command[command.index("--videos") + 1] == "a.MP4,b.MP4"
    assert command[command.index("--camera-profile") + 1] == "gopro_hero_10"
    assert command[command.index("--out") + 1] == str(tmp_path / "deepreefmap")
    assert command[command.index("--mapping") + 1] == "lingbot_map"
    assert "--no-viser" in command


def test_reconstruct_command_uses_an_ungated_segmentation_model_if_not_given(tmp_path):
    # The DeepReefMap default uses the gated DINOv3 backbone, which operates only after a login.
    default = reconstruct_command([Path("a.MP4")], camera_profile="p", out_dir=tmp_path)
    chosen = reconstruct_command(
        [Path("a.MP4")], camera_profile="p", out_dir=tmp_path, segmentation="seg-x"
    )

    assert default[default.index("--segmentation") + 1] == "coralscapesv2-segformer-b5"
    assert chosen[chosen.index("--segmentation") + 1] == "seg-x"


def test_reconstruct_command_adds_the_begin_and_end_times_only_if_given(tmp_path):
    without = reconstruct_command([Path("a.MP4")], camera_profile="p", out_dir=tmp_path)
    with_times = reconstruct_command(
        [Path("a.MP4")], camera_profile="p", out_dir=tmp_path, begin=12.5, end=60.0
    )

    assert "--begin" not in without
    assert "--end" not in without
    assert with_times[with_times.index("--begin") + 1] == "12.5"
    assert with_times[with_times.index("--end") + 1] == "60.0"


def test_make_survey_cloud_writes_the_las_file_from_the_deepreefmap_output(tmp_path):
    recording = tmp_path / "a.MP4"
    recording.write_bytes(b"")
    calls = []

    def fake_run(command, check):
        calls.append(command)
        ply_dir = Path(command[command.index("--out") + 1])
        ply_dir.mkdir(parents=True)
        write_binary_ply(
            ply_dir / "semantic_reference_cloud.ply",
            {
                "x": np.array([1.0], dtype=np.float32),
                "y": np.array([2.0], dtype=np.float32),
                "z": np.array([3.0], dtype=np.float32),
                "red": np.array([4], dtype=np.uint8),
                "green": np.array([5], dtype=np.uint8),
                "blue": np.array([6], dtype=np.uint8),
                "label": np.array([7], dtype=np.int32),
            },
        )
        _write_mapping_outputs(ply_dir)

    las_path = make_survey_cloud(
        [recording], camera_profile="gopro_hero_10", out_dir=tmp_path / "out", run=fake_run
    )

    assert len(calls) == 1
    assert las_path == tmp_path / "out" / "survey_cloud.las"
    assert laspy.read(las_path).classification[0] == 64 + 7


def test_make_survey_cloud_refuses_a_recording_that_does_not_exist(tmp_path):
    with pytest.raises(FileNotFoundError, match="missing.MP4"):
        make_survey_cloud(
            [tmp_path / "missing.MP4"],
            camera_profile="gopro_hero_10",
            out_dir=tmp_path / "out",
            run=lambda command, check: None,
        )


def test_reconstruct_command_refuses_a_recording_path_with_a_comma(tmp_path):
    with pytest.raises(ValueError, match="comma"):
        reconstruct_command([Path("site,A/a.MP4")], camera_profile="p", out_dir=tmp_path)


def test_make_survey_cloud_tells_you_if_deepreefmap_wrote_no_cloud(tmp_path):
    recording = tmp_path / "a.MP4"
    recording.write_bytes(b"")

    with pytest.raises(FileNotFoundError, match="DeepReefMap did not write"):
        make_survey_cloud(
            [recording],
            camera_profile="p",
            out_dir=tmp_path / "out",
            run=lambda command, check: None,
        )


def _tilted_reef(count=2000, degrees=40.0):
    """Make a reef strip that DeepReefMap gives at an angle to its z axis."""
    rng = np.random.default_rng(0)
    x, y = rng.uniform(0.0, 10.0, count), rng.uniform(-2.0, 2.0, count)
    angle = np.radians(degrees)
    tilt = np.array(
        [[1, 0, 0], [0, np.cos(angle), -np.sin(angle)], [0, np.sin(angle), np.cos(angle)]]
    )
    return np.column_stack([x, y, np.zeros(count)]) @ tilt.T, tilt


def _fake_deepreefmap(points, tilt, gravity=True):
    def fake_run(command, check):
        out = Path(command[command.index("--out") + 1])
        out.mkdir(parents=True)
        write_binary_ply(
            out / "semantic_reference_cloud.ply",
            {
                "x": points[:, 0].astype(np.float32),
                "y": points[:, 1].astype(np.float32),
                "z": points[:, 2].astype(np.float32),
                "red": np.zeros(len(points), dtype=np.uint8),
                "green": np.zeros(len(points), dtype=np.uint8),
                "blue": np.zeros(len(points), dtype=np.uint8),
            },
        )
        _write_mapping_outputs(out, gravity)
        outputs = np.load(out / "mapping_outputs.npz")
        poses = outputs["poses_w_c"]
        poses[:, :3, :] = np.einsum("ij,njk->nik", tilt, poses[:, :3, :])
        arrays = {name: outputs[name] for name in outputs.files}
        arrays["poses_w_c"] = poses
        np.savez(out / "mapping_outputs.npz", **arrays)

    return fake_run


@pytest.mark.parametrize(
    ("gravity", "source"), [(True, "gravity"), (False, "geometry"), (None, "geometry")]
)
def test_make_survey_cloud_makes_the_cloud_level(tmp_path, gravity, source):
    recording = tmp_path / "a.MP4"
    recording.write_bytes(b"")
    points, tilt = _tilted_reef()

    las_path = make_survey_cloud(
        [recording],
        camera_profile="p",
        out_dir=tmp_path / "out",
        run=_fake_deepreefmap(points, tilt, gravity),
    )

    las = laspy.read(las_path)
    assert np.ptp(las.z) < 0.01
    report = json.loads((tmp_path / "out" / "survey_cloud.json").read_text())
    assert report["up_source"] == source
    np.testing.assert_allclose(report["up_direction"], tilt @ [0.0, 0.0, 1.0], atol=1e-3)
    np.testing.assert_allclose(
        np.array(report["rotation"]) @ report["up_direction"], [0.0, 0.0, 1.0], atol=1e-6
    )
