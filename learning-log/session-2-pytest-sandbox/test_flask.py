"""Core techniques from "Testing Flask Applications".
https://flask.palletsprojects.com/en/stable/testing/
Uses the app/client/runner fixtures from conftest.py.
Run:  pytest test_flask.py -q
"""
from flask import session


# --- Test client: a basic request -------------------------------------
def test_request_example(client):
    response = client.get("/posts")
    assert b"<h2>Hello, World!</h2>" in response.data


# --- JSON in, JSON out -------------------------------------------------
def test_json_data(client):
    response = client.post("/echo", json={"id": 2, "name": "Flask"})
    assert response.json["you_sent"]["name"] == "Flask"


# --- Following redirects ----------------------------------------------
def test_logout_redirect(client):
    response = client.get("/logout", follow_redirects=True)
    assert len(response.history) == 1          # one redirect happened
    assert response.request.path == "/index"   # landed on the index page


# --- Reading the session AFTER a request (client in a `with` block) ---
def test_access_session(client):
    with client:
        client.post("/login")
        assert session["user_id"] == 1


# --- Setting the session BEFORE a request (session_transaction) -------
def test_modify_session(client):
    with client.session_transaction() as sess:
        sess["user_id"] = 1   # skip the login route entirely
    response = client.get("/me")
    assert response.json["user_id"] == 1


# --- CLI runner --------------------------------------------------------
def test_hello_command(runner):
    result = runner.invoke(args=["hello", "--name", "Flask"])
    assert "Flask" in result.output
