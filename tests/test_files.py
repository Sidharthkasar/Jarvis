"""Tests for tools/files.py — folder creation and the safe-path boundary."""

from pathlib import Path

import security.permissions as permissions
import tools.files as files


def test_create_folder_success(tmp_path, monkeypatch):
    # Point the "desktop" alias and the safe-directory allow-list at a
    # temp dir so the test never touches the real filesystem outside it.
    monkeypatch.setitem(files.LOCATION_ALIASES, "desktop", tmp_path)
    monkeypatch.setattr(files, "DEFAULT_CREATE_LOCATION", tmp_path)
    monkeypatch.setattr(permissions, "SAFE_DIRECTORIES", [tmp_path])

    success, message = files.create_folder("Test Folder", "desktop")

    assert success is True
    assert (tmp_path / "Test Folder").is_dir()
    assert "Test Folder" in message


def test_create_folder_already_exists(tmp_path, monkeypatch):
    monkeypatch.setitem(files.LOCATION_ALIASES, "desktop", tmp_path)
    monkeypatch.setattr(files, "DEFAULT_CREATE_LOCATION", tmp_path)
    monkeypatch.setattr(permissions, "SAFE_DIRECTORIES", [tmp_path])

    (tmp_path / "Existing").mkdir()
    success, message = files.create_folder("Existing", "desktop")

    assert success is False
    assert "already exists" in message


def test_create_folder_blocked_outside_safe_directories(tmp_path, monkeypatch):
    # Safe directories point elsewhere entirely, so any target under
    # tmp_path should be rejected before touching disk.
    other_dir = tmp_path / "elsewhere"
    other_dir.mkdir()
    monkeypatch.setattr(permissions, "SAFE_DIRECTORIES", [other_dir])
    monkeypatch.setitem(files.LOCATION_ALIASES, "desktop", tmp_path)
    monkeypatch.setattr(files, "DEFAULT_CREATE_LOCATION", tmp_path)

    success, message = files.create_folder("Should Not Exist", "desktop")

    assert success is False
    assert not (tmp_path / "Should Not Exist").exists()


def test_list_files_unknown_location():
    success, message = files.list_files("nowhere")
    assert success is False


def test_is_path_safe_rejects_outside_path(tmp_path, monkeypatch):
    safe_dir = tmp_path / "safe"
    safe_dir.mkdir()
    monkeypatch.setattr(permissions, "SAFE_DIRECTORIES", [safe_dir])

    assert permissions.is_path_safe(safe_dir / "ok.txt") is True
    assert permissions.is_path_safe(tmp_path / "outside.txt") is False
