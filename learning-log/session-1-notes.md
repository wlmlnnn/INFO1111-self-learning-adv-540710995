# pytest notes

(from the freeCodeCamp pytest course - Farhan Ali)

## what is pytest

It's a testing framework for python. The main selling points:

- **autodiscovery** - it finds your tests automatically. You don't register them anywhere, you just name them right and run `pytest`. No manual list of tests like some other frameworks.
- **rich assertion introspection** - fancy term, just means when a test fails it gives you a nice clear breakdown of WHY (expected vs actual). Easy to read.
- parameterize + fixtures - run one test with lots of different inputs, and reuse setup objects instead of rebuilding them every time.

naming rules (this is how autodiscovery works):
- files: `test_something.py` OR `something_test.py`
- functions: `test_something()`
- classes: `TestSomething`

PyCharm picks these up and gives you a little play button. Handy. Can use VS Code too but he prefers PyCharm for testing.

## why 

- plain `assert` statements!! no `assertEqual` / `assertTrue` like unittest makes you do
- nice failure reports (the introspection thing again)
- powerful fixtures - setup/teardown, scopes, auto-use
- compatible with unittest + nose, so easy to migrate over
- loads of plugins (e.g. pytest-django)

basically once you get pytest the concepts carry over to other libs.

## setup

```bash
pip install pytest
```

He used 7.4.2 in the vid, says version doesn't really matter. Virtual env optional.

folder structure he used:
```
project/
  source/        <- the actual code
    my_functions.py
    shapes.py
    service.py
    school.py
  tests/         <- pytest finds stuff in here cos of the name
    conftest.py
    test_my_functions.py
    ...
```

running it (from project root):
```bash
pytest tests/test_my_functions.py   # one file
pytest                              # everything
pytest -s                          # show print() output  <- important, prints hidden otherwise
pytest -m slow                     # only tests tagged "slow"
```

---

## 1. basic tests

the code to test:
```python
def add(num1, num2):
    return num1 + num2

def divide(num1, num2):
    if num2 == 0:
        raise ValueError("Cannot divide by zero")
    return num1 / num2
```

the tests:
```python
import pytest
import source.my_functions as my_functions

def test_add():
    result = my_functions.add(1, 4)
    assert result == 5

def test_divide():
    result = my_functions.divide(10, 5)
    assert result == 2
```

note: an empty test (no assert) still PASSES - nothing complained.

### assert 
`assert` checks a condition. True -> carries on. False -> raises `AssertionError` which is what makes the test fail. That AssertionError is exactly what shows up in the fail report. So if you set `assert result == 6` when it's actually 5, pytest tells you the line + that result was 5 but you wanted 6.

### testing for an exception
you can check that code RAISES an error on purpose:
```python
def test_divide_by_zero():
    with pytest.raises(ValueError):
        my_functions.divide(10, 0)
```
passes when that exact exception gets raised. If you put `ZeroDivisionError` but the code raises `ValueError` -> test fails. So match the type to what the code actually throws. (in the vid he switched the function from a ZeroDivisionError to a ValueError and had to update the test to match)

### strings
```python
def test_add_strings():
    result = my_functions.add("I like ", "burgers")
    assert result == "I like burgers"
```
watch the spaces!! he forgot the space after "like" first and it failed.

---

## 2. class-based tests

put related tests in a class `TestWhatever`. Two special methods:
- `setup_method(self, method)` runs BEFORE each test (good for making objects)
- `teardown_method(self, method)` runs AFTER each test (cleanup)

the `method` arg is just the test that's about to run.

```python
import pytest, math
import source.shapes as shapes

class TestCircle:
    def setup_method(self, method):
        self.circle = shapes.Circle(radius=10)

    def teardown_method(self, method):
        del self.circle

    def test_radius(self):
        assert self.circle.radius == 10

    def test_area(self):
        assert self.circle.area() == math.pi * self.circle.radius ** 2

    def test_perimeter(self):
        expected = 2 * math.pi * self.circle.radius
        assert self.circle.perimeter() == expected
```

the point: setup runs fresh for EVERY test so you don't keep remaking the circle. The del in teardown isn't really needed here but matters for bigger stuff. Use `pytest -s` to actually see the setup/teardown prints.

the Circle class:
```python
import math

class Shape:
    def area(self): ...
    def perimeter(self): ...

class Circle(Shape):
    def __init__(self, radius):
        self.radius = radius
    def area(self):
        return math.pi * self.radius ** 2
    def perimeter(self):
        return 2 * math.pi * self.radius
```

---

## 3. fixtures

fixtures = reusable setup for plain FUNCTION tests (the function version of setup_method). Define with `@pytest.fixture`, then just pass the name as an argument to your test.

```python
import pytest
import source.shapes as shapes

@pytest.fixture
def my_rectangle():
    return shapes.Rectangle(10, 20)

def test_area(my_rectangle):
    assert my_rectangle.area() == 10 * 20

def test_perimeter(my_rectangle):
    assert my_rectangle.perimeter() == 2 * (10 + 20)
```

before this he was making `rectangle = shapes.Rectangle(10, 20)` in BOTH tests - repeating himself. Fixture kills the duplication. Name it whatever you want.

### conftest.py - global fixtures
stick fixtures in `tests/conftest.py` and every test file can use them automatically, no import needed.

```python
# tests/conftest.py
import pytest
import source.shapes as shapes

@pytest.fixture
def my_rectangle():
    return shapes.Rectangle(10, 20)

@pytest.fixture
def weird_rectangle():
    return shapes.Rectangle(5, 6)
```

good for big codebases w/ shared objects. He said DON'T over-abuse it though, don't dump everything in there.

---

## 4. marks (tagging tests)

marks add metadata / tags to tests to change how they run.

```python
import pytest, time

@pytest.mark.slow
def test_very_slow():
    time.sleep(5)
    assert my_functions.add(1, 4) == 5

@pytest.mark.skip(reason="This feature is currently broken")
def test_add():
    assert my_functions.add(1, 2) == 3

@pytest.mark.xfail(reason="We know we cannot divide by zero")
def test_divide_zero():
    assert my_functions.divide(4, 0)
```

- `slow` -> custom tag, run only these with `pytest -m slow`
- `skip` -> skips it, shows up as `s` in output. good for "come back later", and tells teammates why
- `xfail` -> you KNOW it'll fail, shows as `x`, doesn't count as a real fail

custom marks like `slow` throw a warning (not a failure) unless you register them in config.

---

## 5. parameterize

run the same test with a bunch of input/expected pairs. way cleaner than a for loop (loops get messy + ruin readability).

his light bulb analogy: instead of writing a separate test per battery brand, write ONE test and feed it each brand.

```python
import pytest
import source.shapes as shapes

@pytest.mark.parametrize("side_length, expected_area", [
    (5, 25),
    (4, 16),
    (9, 81),
])
def test_multiple_square_areas(side_length, expected_area):
    assert shapes.Square(side_length).area() == expected_area
```

how it maps: the string lists the param names. The list of tuples = the values. First item of each tuple -> side_length, second -> expected_area. Each tuple shows up as its own dot in the output (3 tuples = 3 tests). Number of names HAS to match number of values per tuple or you get an error.

Square just inherits from Rectangle:
```python
class Square(Rectangle):
    def __init__(self, side_length):
        super().__init__(side_length, side_length)
```

did 2 tests w/ 3 params each = 6 tests at face value but barely any code. nice.

---

## 6. mocking 

mocking = replace external dependencies (APIs, databases) with fake controlled versions so you isolate YOUR code.

when to use it: dependency is slow / costs money / rate limits / can't guarantee same result each time. Like an API can be down or change its data - you don't want your test depending on that. You're testing your handling, not their service.

`mock` comes with python's `unittest` (since 3.3ish) so no install needed. <- callback to "pytest works with other test libs"

### mocking a db
```python
# source/service.py
database = {1: "Alice", 2: "Bob", 3: "Charlie"}

def get_user_from_db(user_id):
    return database[user_id]
```
```python
import pytest
from unittest import mock

@mock.patch("source.service.get_user_from_db")
def test_get_user_from_db(mock_get_user_from_db):
    mock_get_user_from_db.return_value = "Mocked Alice"
    username = service.get_user_from_db(1)
    assert username == "Mocked Alice"
```
`@mock.patch("path.to.thing")` swaps it out, the mock gets injected as the test arg. Set `.return_value` to control what it gives back. The arg name doesn't have to match anything, just readability.

### mocking an API
```python
# source/service.py
import requests

def get_users():
    response = requests.get("https://jsonplaceholder.typicode.com/users")
    if response.status_code == 200:
        return response.json()
    raise requests.HTTPError()
```
```python
@mock.patch("requests.get")
def test_get_users(mock_get):
    mock_response = mock.Mock()
    mock_response.status_code = 200
    mock_response.json.return_value = {"id": 1, "name": "John Doe"}
    mock_get.return_value = mock_response

    data = service.get_users()
    assert data == {"id": 1, "name": "John Doe"}

@mock.patch("requests.get")
def test_get_users_error(mock_get):
    mock_response = mock.Mock()
    mock_response.status_code = 400
    mock_get.return_value = mock_response

    with pytest.raises(requests.HTTPError):
        service.get_users()
```

KEY detail that confused me: `status_code` is a property so you set it directly, but `json` is a METHOD so you do `.json.return_value`. That's why one has return_value and the other doesn't.

his rule of thumb: mock when the test depends on something external that can't guarantee the same result every time.

---

## 7. using ChatGPT to write tests

you can just paste your code and ask it to write the tests.

his prompt: *"Using pytest and the functions that come with it such as fixtures, parametrize, raises and mark wherever necessary, test the following code: [code]"* (he also themed it after Harry Potter for fun lol)

takeaways:
- it does fixtures / parametrize / raises pretty well
- GPT-4 did slightly better than 3.5 (used parametrize, better naming) but not a huge gap
- it sometimes gets edge cases wrong - there was a `<=` vs `<` off-by-one boundary bug
- watch out: it tried to fix the SOURCE code instead of the test. he wasn't a fan of that. always review.
- good for catching cases you'd miss yourself, but verify everything

---

## cheat sheet

```
pytest                 run all
pytest test_file.py    one file
pytest -s              show prints
pytest -m slow         only "slow" tagged
pytest -v              verbose
```

stuff to remember:
- name files/funcs/classes properly -> autodiscovery
- plain assert
- pytest.raises for exceptions
- setup_method / teardown_method in classes
- @pytest.fixture (+ conftest.py for global) to reuse setup
- marks: skip, xfail, custom tags
- @pytest.mark.parametrize for many inputs
- mock.patch to fake external stuff
