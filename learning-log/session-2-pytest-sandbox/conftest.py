"""Shared Flask fixtures (app, client, runner).
Straight from the Flask testing docs' recommended layout.
"""
import pytest
from app import create_app


@pytest.fixture()
def app():
    app = create_app()
    app.config.update({"TESTING": True})
    # setup could go here (e.g. create a test database)
    yield app
    # teardown could go here (e.g. drop the database)


@pytest.fixture()
def client(app):
    return app.test_client()


@pytest.fixture()
def runner(app):
    return app.test_cli_runner()
