"""Shared pytest fixtures for the INFO1111-Platform test suite.

Two fixtures are provided:
  * profiles_dir - a temporary data/profiles directory. All of the app's
    file paths (profiles, passwords, bookings, notifications) are redirected
    here with monkeypatch so tests never read or write the real data/ folder.
  * client       - a Flask test client wired to the temp directory above.
"""
import json
import sys
from pathlib import Path

import pytest

# Make app.py importable: the repo root is the parent of this tests/ folder.
ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))

import app as platform  # noqa: E402  (import after sys.path tweak)


@pytest.fixture
def profiles_dir(tmp_path, monkeypatch):
    """Point the app at a throwaway data directory for the duration of a test.

    The helper functions in app.py look their paths up as module globals at
    call time, so monkeypatching those globals is enough to redirect all I/O.
    """
    data = tmp_path / "data"
    profiles = data / "profiles"
    profiles.mkdir(parents=True)

    monkeypatch.setattr(platform, "DATA_DIR", data)
    monkeypatch.setattr(platform, "PROFILES_DIR", profiles)
    monkeypatch.setattr(platform, "PASSWORDS_FILE", data / "passwords.txt")
    monkeypatch.setattr(platform, "BOOKINGS_FILE", data / "bookings.jsonl")
    monkeypatch.setattr(platform, "NOTES_FILE", data / "notifications.jsonl")

    return profiles


@pytest.fixture
def client(profiles_dir):
    """A Flask test client. Depends on profiles_dir so any writes the request
    triggers (e.g. saving a new profile) land in the temp directory."""
    platform.app.config.update(TESTING=True)
    return platform.app.test_client()
