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
