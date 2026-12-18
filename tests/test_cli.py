"""Tests for the reefmap command."""

import pytest

from reefmap import __version__
from reefmap.cli import main


def test_version_option_shows_the_package_version(capsys):
    with pytest.raises(SystemExit) as stop:
        main(["--version"])

    assert stop.value.code == 0
    assert capsys.readouterr().out.strip() == f"reefmap {__version__}"


def test_no_arguments_shows_usage_and_stops_with_error(capsys):
    with pytest.raises(SystemExit) as stop:
        main([])

    assert stop.value.code == 2
    assert "usage: reefmap" in capsys.readouterr().err


def test_export_las_writes_a_las_file(tmp_path):
    import laspy
    import numpy as np
    from ply_files import write_binary_ply

    write_binary_ply(
        tmp_path / "cloud.ply",
        {
            "x": np.array([1.0], dtype=np.float32),
            "y": np.array([2.0], dtype=np.float32),
            "z": np.array([3.0], dtype=np.float32),
            "red": np.array([1], dtype=np.uint8),
            "green": np.array([2], dtype=np.uint8),
            "blue": np.array([3], dtype=np.uint8),
        },
    )

    main(["export-las", str(tmp_path / "cloud.ply"), str(tmp_path / "cloud.las")])

    assert len(laspy.read(tmp_path / "cloud.las").points) == 1


def test_survey_cloud_gives_the_options_to_the_stage(tmp_path, monkeypatch):
    from reefmap import cli

    received = {}

    def fake_make_survey_cloud(recordings, **options):
        received["recordings"] = recordings
        received.update(options)
        return tmp_path / "out" / "survey_cloud.las"

    monkeypatch.setattr(cli, "make_survey_cloud", fake_make_survey_cloud)

    main(
        [
            "survey-cloud",
            "a.MP4",
            "b.MP4",
            "--camera-profile",
            "gopro_hero_10",
            "--out",
            str(tmp_path / "out"),
            "--begin",
            "5",
        ]
    )

    assert [str(path) for path in received["recordings"]] == ["a.MP4", "b.MP4"]
    assert received["camera_profile"] == "gopro_hero_10"
    assert received["out_dir"] == tmp_path / "out"
    assert received["mapping"] == "lingbot_map"
    assert received["begin"] == 5.0
    assert received["end"] is None
    assert received["segmentation"] == "coralscapesv2-segformer-b5"


def test_usable_segments_writes_the_json_file(tmp_path, monkeypatch):
    from reefmap import cli
    from reefmap.recording_segments import RecordingSegments

    received = {}

    def fake_find(recording, **options):
        received["recording"] = recording
        received.update(options)
        return RecordingSegments(recording, options["sample_fps"], [(1.0, 40.0)], [])

    monkeypatch.setattr(cli, "find_usable_segments", fake_find)

    main(
        ["usable-segments", "a.MP4", "--out", str(tmp_path / "segments.json"), "--min-length", "20"]
    )

    assert str(received["recording"]) == "a.MP4"
    assert received["sample_fps"] == 2.0
    assert received["min_length"] == 20.0
    assert received["max_gap"] == 5.0
    assert '"begin": 1.0' in (tmp_path / "segments.json").read_text()


def test_virtual_views_gives_the_options_to_the_stage(tmp_path, monkeypatch):
    from reefmap import cli

    received = {}

    def fake_cut(recording, out_dir, **options):
        received.update(recording=recording, out_dir=out_dir, **options)
        return [out_dir / "a.mp4"]

    monkeypatch.setattr(cli, "cut_virtual_views", fake_cut)

    main(["virtual-views", "360.mp4", "--out", str(tmp_path), "--width", "640", "--height", "480"])

    assert str(received["recording"]) == "360.mp4"
    assert received["out_dir"] == tmp_path
    assert received["width"] == 640
    assert received["height"] == 480
    assert received["h_fov"] == 90.0


def test_export_copc_writes_a_copc_file(tmp_path):
    import laspy
    import numpy as np

    header = laspy.LasHeader(point_format=7, version="1.4")
    las = laspy.LasData(header)
    las.x, las.y, las.z = np.array([1.0, 2.0]), np.array([3.0, 4.0]), np.array([5.0, 6.0])
    las.write(tmp_path / "cloud.las")

    main(["export-copc", str(tmp_path / "cloud.las"), str(tmp_path / "cloud.copc.laz")])

    with laspy.CopcReader.open(tmp_path / "cloud.copc.laz") as reader:
        assert len(reader.query()) == 2
