"""New bits from the pytest "Get Started" page.
https://docs.pytest.org/en/stable/getting-started.html
(skipped first-test / raises / basic class - already covered in pytest_guide.md)
Run:  pytest test_getting_started.py -q
"""
import pytest


# --- Each test gets its OWN class instance ----------------------------
# class attrs are shared, but instance attrs set in one test don't leak
# into the next - good isolation, easy to trip over.
class TestClassDemoInstance:
    value = 0   # class attribute

    def test_one(self):
        self.value = 1          # sets an *instance* attr just for this test
        assert self.value == 1

    def test_two(self):
        assert self.value == 0  # fresh instance -> back to the class default


# --- pytest.approx: compare floats without manual tolerance -----------
def test_sum():
    assert (0.1 + 0.2) == pytest.approx(0.3)


# --- tmp_path: built-in fixture, unique temp dir per test -------------
def test_needsfiles(tmp_path):
    f = tmp_path / "hello.txt"
    f.write_text("hi")
    assert f.read_text() == "hi"
    assert tmp_path.is_dir()
