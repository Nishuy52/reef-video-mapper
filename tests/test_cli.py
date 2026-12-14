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
