"""Integration tests that drive the Flask test client through real routes:
signup, login, profile-edit, and profile-search.

Also includes:
  * a parametrised test for the signup username field (empty / duplicate /
    valid), and
  * a monkeypatch test that simulates a profile file going missing.

These talk to the app end-to-end (HTTP request -> route -> file I/O), using
the temp `profiles_dir` + `client` fixtures from conftest.py so nothing
touches the real data/ folder.
"""
import json

import pytest

import app as platform  # repo root is already on sys.path via conftest.py


# --------------------- small helpers ---------------------

def signup(client, **fields):
    """POST to /signup with sensible defaults; override any field."""
    form = {
        "name": "",
        "username": "",
        "password": "pw",
        "classes": "",
        "dob": "",
        "address": "",
        "availability": "",
    }
    form.update(fields)
    return client.post("/signup", data=form, follow_redirects=False)


def saved_profile(profiles_dir, username):
    return json.loads((profiles_dir / f"{username}.json").read_text())


# =================== signup ===================

def test_signup_creates_profile_and_logs_in(client, profiles_dir):
    resp = signup(client, username="alice", name="Alice Smith", classes="INFO1111")
    # redirected to the profile page on success
    assert resp.status_code == 302
    assert resp.headers["Location"].endswith("/profile")
    # profile was persisted
    assert (profiles_dir / "alice.json").exists()
    # signup also logged her in, so /profile now renders her details
    page = client.get("/profile")
    assert page.status_code == 200
    assert b"Alice Smith" in page.data


# =================== login ===================

def test_login_success_redirects_home(client, profiles_dir):
    signup(client, username="bob", password="secret", name="Bob")
    client.get("/logout")  # drop the session signup created
    resp = client.post("/login", data={"username": "bob", "password": "secret"})
    assert resp.status_code == 302
    assert resp.headers["Location"].endswith("/")


def test_login_invalid_shows_error(client, profiles_dir):
    signup(client, username="carol", password="right", name="Carol")
    client.get("/logout")
    resp = client.post("/login", data={"username": "carol", "password": "wrong"})
    assert resp.status_code == 200
    assert b"Invalid credentials" in resp.data


# =================== profile edit ===================

def test_profile_edit_persists_changes(client, profiles_dir):
    signup(client, username="dave", name="Dave", classes="OLD")
    # session is set from signup, so POST /profile edits Dave's own profile
    client.post(
        "/profile",
        data={
            "name": "Dave New",
            "classes": "INFO1111, COMP1010",
            "dob": "2000-01-01",
            "address": "1 Test St",
            "availability": "Mon 09:00-10:00",
        },
    )
    prof = saved_profile(profiles_dir, "dave")
    assert prof["name"] == "Dave New"
    assert prof["classes"] == ["INFO1111", "COMP1010"]
    assert prof["availability"] == [{"day": "Mon", "start": "09:00", "end": "10:00"}]


def test_profedit_route_creates_missing_profile(client, profiles_dir):
    # /profile/<username> builds a minimal profile if the file doesn't exist
    assert not (profiles_dir / "zoe.json").exists()
    client.post("/profile/zoe", data={"name": "Zoe", "classes": "X", "availability": ""})
    prof = saved_profile(profiles_dir, "zoe")
    assert prof["name"] == "Zoe"
    assert prof["classes"] == ["X"]


# =================== profile search ===================

def test_search_json_by_username(client, profiles_dir):
    signup(client, username="erin", name="Erin Jones", classes="INFO1111")
    resp = client.get("/profiles/search", query_string={"query": "erin", "format": "json"})
    assert resp.status_code == 200
    usernames = [r["username"] for r in resp.get_json()["results"]]
    assert "erin" in usernames


def test_search_html_by_class(client, profiles_dir):
    signup(client, username="finn", name="Finn", classes="MATH1001")
    signup(client, username="gail", name="Gail", classes="MATH1001")
    resp = client.get("/profiles/search", query_string={"query": "MATH1001"})
    assert resp.status_code == 200
    assert b"Finn" in resp.data and b"Gail" in resp.data


def test_search_no_match_returns_empty(client, profiles_dir):
    signup(client, username="hugo", name="Hugo", classes="INFO1111")
    resp = client.get("/profiles/search", query_string={"query": "nope", "format": "json"})
    assert resp.get_json()["results"] == []


# =================== parametrised: username variants ===================

@pytest.mark.parametrize(
    "username, make_duplicate, expect_redirect",
    [
        ("", False, False),       # empty -> "Username required", nothing saved
        ("dup", True, True),      # duplicate -> app overwrites (no uniqueness check)
        ("valid", False, True),   # valid -> redirect to /profile
    ],
    ids=["empty", "duplicate", "valid"],
)
def test_signup_username_variants(client, profiles_dir, username, make_duplicate, expect_redirect):
    if make_duplicate:
        first = signup(client, username=username, name="First")
        assert first.status_code == 302
        assert (profiles_dir / f"{username}.json").exists()

    resp = signup(client, username=username, name="Second")

    if expect_redirect:
        assert resp.status_code == 302
        assert (profiles_dir / f"{username}.json").exists()
        if make_duplicate:
            # NOTE: the signup route has NO duplicate check - a second signup
            # with the same username silently overwrites the first profile.
            # Worth flagging as a bug; here we just document the behaviour.
            assert saved_profile(profiles_dir, username)["name"] == "Second"
    else:
        # empty username: route re-renders the form with an error, saves nothing
        assert resp.status_code == 200
        assert b"Username required" in resp.data


# =================== monkeypatch: missing profile file ===================

def test_login_when_profile_file_missing(client, profiles_dir, monkeypatch):
    # The user has a password, but pretend their profile JSON has vanished.
    signup(client, username="ghost", password="pw", name="Ghost")
    client.get("/logout")

    # Simulate the missing file: load_profile returns None as if it's gone.
    monkeypatch.setattr(platform, "load_profile", lambda username: None)

    resp = client.post("/login", data={"username": "ghost", "password": "pw"})
    # Login still succeeds and doesn't crash - the route guards `if prof:`
    assert resp.status_code == 302
    assert resp.headers["Location"].endswith("/")
