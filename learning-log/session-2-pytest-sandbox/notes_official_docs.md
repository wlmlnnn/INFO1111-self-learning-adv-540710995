# pytest + flask - official docs notes

Worked through the official pages and dropped runnable examples in this folder.
All 13 tests pass: `python -m pytest -q` (or `pytest -q`).
(only kept the NEW stuff - basics like assert/raises/basic classes/basic
fixtures are already in pytest_guide.md, no point retyping them.)

files:
- `test_getting_started.py` - pytest Get Started page
- `test_fixtures.py` - Fixtures reference page
- `app.py` + `conftest.py` + `test_flask.py` - Flask testing page

---

## Get Started (docs.pytest.org/en/stable/getting-started.html)

new bits beyond the freeCodeCamp notes:

- **first test** - put a func + a `test_` func in `test_sample.py`, run `pytest`. The fail report shows the intermediate value (`assert 4 == 5  where 4 = func(3)`). That's the "assertion introspection".
- **discovery** - runs every `test_*.py` / `*_test.py` in the cwd + subfolders.
- **classes** - just prefix with `Test`, no subclassing needed. BUT each test gets its OWN instance of the class. Class *attributes* are shared, instance attrs set in one test don't carry to the next. (see TestClassDemoInstance - test_one sets self.value=1 but test_two still sees the class default 0)
- **pytest.approx** - compare floats without manual tolerance: `assert 0.1 + 0.2 == pytest.approx(0.3)`. works on scalars, lists, numpy arrays.
- **tmp_path** - built-in fixture, just list it as an arg. gives a unique `pathlib.Path` temp dir per test. no setup needed.
- `pytest --fixtures` lists all available fixtures (builtin + yours).
- `-q` = quiet output.

note: pytest is on v9 now. `pip install -U pytest`.

---

## Fixtures reference (docs.pytest.org/en/stable/reference/fixtures.html)

the deeper fixture rules:

- **fixtures request other fixtures** - a fixture can take another fixture as an arg. pytest resolves from the TEST's point of view, so a module-level fixture can use a class-level one as long as the test can see both.
- **availability / scope of visibility** - fixture defined in a class -> only that class. defined at module level -> whole module. `conftest.py` -> whole directory (+ subdirs), no import needed. tests search UPWARD only, never down into a sibling/child scope. third-party plugin fixtures are searched LAST.
- **instantiation order** depends on 3 things (NOT definition order):
  1. **scope** - bigger scope runs first: session -> package -> module -> class -> function
  2. **dependencies** - if `b` requests `a`, `a` runs first
  3. **autouse** - autouse fixtures run before non-autouse in the same scope
- **fixture scopes**: `function` (default), `class`, `module`, `package`, `session`. set with `@pytest.fixture(scope="module")`. higher scope = created once and reused = faster.
- **autouse** - `@pytest.fixture(autouse=True)` runs for every test that can reach it WITHOUT being requested. handy but be careful, it fires everywhere in scope.
- a fixture can request `b` just to force "run after b" even if it doesn't use b's return.
- `pytest --setup-plan test_x.py` prints the fixture execution order for a test. `pytest --fixtures` lists what's available.

(yield fixtures: code before `yield` = setup, after = teardown. the Flask `app` fixture below uses this.)

---

## Testing Flask Applications (flask.palletsprojects.com/en/stable/testing/)

- uses pytest. recommended layout: fixtures live in `tests/conftest.py`.
- **the 3 standard fixtures** (app-factory pattern):
  - `app` - builds the app, sets `TESTING=True`, `yield`s it (setup before / teardown after the yield - e.g. create + drop a test db)
  - `client` - `app.test_client()`, fires requests WITHOUT a live server
  - `runner` - `app.test_cli_runner()`, runs CLI commands
- **test client requests**: `client.get("/path")`, `client.post(...)`. returns a response.
  - `response.data` = raw bytes, `response.get_data(as_text=True)` or `response.text` = string
  - `query_string={...}` for `?key=val` args, `headers={...}` for headers
  - `data={...}` for form data (auto multipart/urlencoded). file = open in `"rb"`.
  - `json={...}` to send JSON; `response.json` to read JSON back
- **redirects**: `follow_redirects=True`. `response.history` = tuple of redirects, `response.request.path` = where it ended up.
- **session**:
  - read after a request: use `with client:` block, then `session[...]` stays accessible
  - set before a request: `with client.session_transaction() as sess: sess[...] = ...` (skips the login route)
- **CLI**: `runner.invoke(args="hello")` or `args=["hello", "--name", "Flask"]`, check `result.output`.
- **active context** (for funcs that touch `request`/`session`/`current_app` without a full request):
  - `with app.app_context():` - app context (db queries etc)
  - `with app.test_request_context("/path", method="POST", data={...}):` - request context. note: does NOT run `before_request` hooks.
- general rule: test the code YOU wrote, not the library's.
