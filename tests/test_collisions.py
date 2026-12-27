import subprocess
import sys
from pathlib import Path

import pytest

PROGRAM = Path(__file__).resolve().parents[1] / "date2name" / "__init__.py"


@pytest.mark.parametrize("dryrun", [False, True])
@pytest.mark.parametrize("kind", ["file", "directory", "broken_symlink", "symlink"])
def test_existing_destination_is_preserved(tmp_path, dryrun, kind):
    source = tmp_path / "2026-01-02 notes"
    target = tmp_path / "notes"
    if kind == "directory":
        source.mkdir()
        (source / "source.txt").write_text("source data")
        target.mkdir()
    else:
        source.write_text("source data")
        if kind == "file":
            target.write_text("destination data")
        else:
            referent = tmp_path / "referent"
            if kind == "symlink":
                referent.write_text("destination data")
            target.symlink_to(referent)
            original_link_target = target.readlink()
    command = [sys.executable, str(PROGRAM), "--remove"]
    if dryrun:
        command.append("--dryrun")
    result = subprocess.run(command + [str(source)], capture_output=True, text=True)
    assert result.returncode == 1
    assert "destination already exists" in result.stdout + result.stderr
    if kind == "directory":
        assert (source / "source.txt").read_text() == "source data"
        assert list(target.iterdir()) == []
    else:
        assert source.read_text() == "source data"
        if kind == "file":
            assert target.read_text() == "destination data"
        else:
            assert target.is_symlink()
            assert target.readlink() == original_link_target
            if kind == "symlink":
                assert referent.read_text() == "destination data"


@pytest.mark.parametrize("dryrun", [False, True])
@pytest.mark.parametrize("name", ["2026-01-02 notes", "notes"])
def test_free_destination_and_unchanged_name(tmp_path, dryrun, name):
    source = tmp_path / name
    source.write_text("source data")
    command = [sys.executable, str(PROGRAM), "--remove"]
    if dryrun:
        command.append("--dryrun")
    result = subprocess.run(command + [str(source)], capture_output=True, text=True)
    assert result.returncode == 0
    expected = source if dryrun else tmp_path / "notes"
    assert expected.read_text() == "source data"
    assert len(list(tmp_path.iterdir())) == 1
