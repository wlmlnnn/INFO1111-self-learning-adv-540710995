# Reflection

## What I built

I added an automated test suite for the study-meeting platform using **pytest**,
**pytest-flask**, and **pytest-cov**, plus a GitHub Actions workflow that runs
the suite on every push.

The tests live in `tests/`:

- `conftest.py` - two fixtures: a temporary `profiles_dir` that monkeypatches
  the app's data-file paths (profiles, passwords, bookings, notifications) so
  tests never touch the real `data/` folder, and a Flask `client`.
- `test_parsing.py` - the classes and availability form parsers (split/strip,
  blank/malformed handling).
- `test_integration.py` - end-to-end route tests for signup, login,
  profile-edit and profile-search; a parametrised username test
  (empty / duplicate / valid); and a monkeypatch test that simulates a missing
  profile file.

All 18 tests pass.

## Coverage

Line coverage is **40%** (`pytest --cov=app`). The report is generated as HTML
in `htmlcov/` (gitignored).

The covered code is the auth + profile + search paths I tested directly. The
**untested 60%** is mostly:

- the pure availability helpers - `parse_availability_slots`, `intersectSlots`,
  `slots_2_blocks`, `block_start_end_options`, `conflicts`, `_add_30`
- the booking wizard routes (`/bookings/new/...`) and `loadRooms`
- notifications - `get_user_notifications`, `set_notification_read`,
  `set_all_notifications_read`, and the `/inbox` routes
- the `/availability` visualisation and `/diag/*` diagnostics routes
- the `if __name__ == '__main__'` startup block

## What I learned

- Fixtures + `monkeypatch` give real test isolation: I could redirect all file
  I/O to a temp dir so the suite is repeatable and never corrupts real data.
- Driving the app through the Flask test client tests routing, sessions and
  file writes together, closer to how the app is actually used.
- `@pytest.mark.parametrize` collapsed three username cases into one readable
  test.
- Coverage is a guide, not a goal - 40% honestly reflects that I focused on the
  core user flows first. The pure helper functions are the cheapest next win
  because they take plain inputs and need no client.

## Limitations / next steps

- Add unit tests for the availability helpers (quick, high-coverage gain).
- Cover the booking wizard end-to-end with overlapping-availability profiles.
- Two bugs the tests surfaced (no duplicate-username check; `/profile` GET
  crashing on a missing profile file) are recorded in `tests/REFLECTION.md` and
  left unfixed for now.
