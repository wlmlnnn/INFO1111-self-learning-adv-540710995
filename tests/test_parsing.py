"""Unit tests for the two form-parsing helpers in app.py:

  * classes      - the comma-separated "classes" field is split, stripped,
                   and empty items dropped.
  * availability - each non-blank line of the availability textarea
                   ("Mon 09:00-11:00") becomes {'day','start','end'}.

Both are currently inline in the /signup (and /profile) routes, so we
exercise them through the Flask test client: POST the form, then read the
saved profile JSON back from the temp profiles directory and assert on it.
"""
import json


def signup(client, **fields):
    """POST to /signup with sensible defaults, overriding any field given."""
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
    """Read back the profile JSON the route just wrote."""
    return json.loads((profiles_dir / f"{username}.json").read_text())


# --------------------- classes parsing ---------------------

def test_classes_split_and_strip(client, profiles_dir):
    signup(client, username="u1", classes="MATH101, COMP1010 ,PHYS1001")
    prof = saved_profile(profiles_dir, "u1")
    assert prof["classes"] == ["MATH101", "COMP1010", "PHYS1001"]


def test_classes_drops_empty_items(client, profiles_dir):
    # stray commas and whitespace-only items should disappear
    signup(client, username="u2", classes="A,,  ,B,")
    prof = saved_profile(profiles_dir, "u2")
    assert prof["classes"] == ["A", "B"]


def test_classes_empty_string_gives_empty_list(client, profiles_dir):
    signup(client, username="u3", classes="")
    prof = saved_profile(profiles_dir, "u3")
    assert prof["classes"] == []


# --------------------- availability text parsing ---------------------

def test_availability_basic(client, profiles_dir):
    signup(
        client,
        username="u4",
        availability="Mon 09:00-11:00\nWed 14:00-15:30",
    )
    prof = saved_profile(profiles_dir, "u4")
    assert prof["availability"] == [
        {"day": "Mon", "start": "09:00", "end": "11:00"},
        {"day": "Wed", "start": "14:00", "end": "15:30"},
    ]


def test_availability_skips_blank_and_malformed(client, profiles_dir):
    # blank lines, whitespace-only lines, and lines without a "day time-time"
    # shape are silently dropped (the route wraps each line in try/except)
    text = "\nMon 09:00-10:00\n   \nbadline\nFri 12:00-13:00"
    signup(client, username="u5", availability=text)
    prof = saved_profile(profiles_dir, "u5")
    assert prof["availability"] == [
        {"day": "Mon", "start": "09:00", "end": "10:00"},
        {"day": "Fri", "start": "12:00", "end": "13:00"},
    ]


def test_availability_strips_inner_whitespace(client, profiles_dir):
    # "Mon 09:00 - 11:00" -> start/end get .strip()'d after splitting on '-'
    signup(client, username="u6", availability="Mon 09:00 - 11:00")
    prof = saved_profile(profiles_dir, "u6")
    assert prof["availability"] == [
        {"day": "Mon", "start": "09:00", "end": "11:00"},
    ]
