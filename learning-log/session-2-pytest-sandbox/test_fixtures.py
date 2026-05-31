"""New fixture concepts from the "Fixtures reference" page.
https://docs.pytest.org/en/stable/reference/fixtures.html
(basic @pytest.fixture + conftest already covered in pytest_guide.md)
The new stuff: scopes, instantiation order, autouse.
Run:  pytest test_fixtures.py -q
"""
from __future__ import annotations
import pytest


# --- Higher-scoped fixtures run before lower-scoped ones ---------------
@pytest.fixture(scope="session")
def s_order():
    return []


@pytest.fixture                       # function scope (default)
def func_fix(s_order):
    s_order.append("function")


@pytest.fixture(scope="module")
def mod_fix(s_order):
    s_order.append("module")


@pytest.fixture(scope="session")
def sess_fix(s_order):
    s_order.append("session")


def test_scope_order(func_fix, mod_fix, sess_fix, s_order):
    # order is by scope size, NOT the order I listed them: session->module->function
    assert s_order == ["session", "module", "function"]


# --- Same scope: order follows the dependency chain -------------------
@pytest.fixture
def d_order():
    return []


@pytest.fixture
def a(d_order):
    d_order.append("a")


@pytest.fixture
def b(a, d_order):          # b depends on a
    d_order.append("b")


@pytest.fixture
def c(b, d_order):          # c depends on b
    d_order.append("c")


def test_dependency_order(c, d_order):
    # requesting c pulls in b, which pulls in a -> a, b, c
    assert d_order == ["a", "b", "c"]


# --- autouse: runs without being requested ----------------------------
@pytest.fixture
def au_order():
    return []


@pytest.fixture(autouse=True)
def auto(au_order):
    au_order.append("auto")


def test_autouse_runs(au_order):
    # never asked for `auto`, but autouse=True ran it anyway
    assert au_order == ["auto"]
