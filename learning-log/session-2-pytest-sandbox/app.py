"""A tiny Flask app to test, built with the application-factory pattern
so the Flask testing docs' fixtures apply directly.
https://flask.palletsprojects.com/en/stable/testing/
"""
import click
from flask import Flask, request, session, redirect, url_for, jsonify


def create_app():
    app = Flask(__name__)
    app.secret_key = "dev-secret"   # needed for sessions

    @app.route("/posts")
    def posts():
        return "<h2>Hello, World!</h2>"

    @app.route("/greet")
    def greet():
        # read a query-string arg: /greet?name=Flask
        name = request.args.get("name", "stranger")
        return f"Hello, {name}!"

    @app.route("/echo", methods=["POST"])
    def echo():
        # accepts JSON, echoes it back as JSON
        data = request.get_json()
        return jsonify({"you_sent": data})

    @app.route("/login", methods=["POST"])
    def login():
        session["user_id"] = 1
        return "ok"

    @app.route("/logout")
    def logout():
        session.clear()
        return redirect(url_for("index"))

    @app.route("/index")
    def index():
        return "index page"

    @app.route("/me")
    def me():
        return jsonify({"user_id": session.get("user_id")})

    # a CLI command to exercise the test_cli_runner
    @app.cli.command("hello")
    @click.option("--name", default="World")
    def hello_command(name):
        click.echo(f"Hello, {name}!")

    return app
