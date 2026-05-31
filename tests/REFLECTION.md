# testing reflection

notes on what the tests turned up. NOT fixing the app right now - just
recording these so I can come back to them.

## bugs / issues the tests exposed

### 1. signup has no duplicate-username check
in `signup()`, the only validation is `if not username`. If you sign up with a
username that already exists, it just calls `save_profile()` again and
**overwrites** the existing profile (and appends another line to passwords.txt).

- where: `app.py`, `/signup` route
- effect: one user can clobber another user's account by picking the same name
- the parametrised test `test_signup_username_variants[duplicate]` currently
  documents the *actual* (overwrite) behaviour, not the desired one.
- fix later: check `load_profile(username)` / passwords_map before saving and
  return an error like "Username already taken". Then flip that test to assert
  status 200 + error message instead of a redirect.

### 2. /profile (GET) crashes if the profile file is missing
the `/profile` route does `prof = load_profile(username)` then builds
`user_vm` with `prof.get('name', ...)`. If the logged-in user's JSON file is
gone, `load_profile` returns `None` and `None.get(...)` raises -> 500 error.

- where: `app.py`, `/profile` route (the part after the POST block)
- effect: a logged-in user with a deleted/corrupt profile file gets a server
  error instead of a graceful page
- that's why the monkeypatch test goes through `/login` (which guards with
  `if prof:`) instead of `/profile` - login handles the missing file, the
  profile GET does not.
- fix later: guard with `if not prof: return render_template('profile.html', user=None)`
  (or recreate a minimal profile), then add a test hitting `/profile` with a
  monkeypatched missing profile and assert 200.

## what i practised here

- temp-dir fixture + monkeypatch to redirect the app's file I/O so tests never
  touch the real `data/` folder (test isolation)
- driving routes end-to-end with the Flask test client (signup/login/edit/search)
- `@pytest.mark.parametrize` with `ids=` to cover empty/duplicate/valid in one test
- `monkeypatch.setattr` to simulate a missing file without deleting anything
- tests can document current behaviour even when it's wrong - then become the
  spec once you fix the bug
