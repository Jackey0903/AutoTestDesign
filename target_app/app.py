from __future__ import annotations

import re
import time
from dataclasses import dataclass

from flask import Flask, redirect, render_template_string, request, session, url_for


SESSION_TIMEOUT_SECONDS = 15 * 60
USERNAME_RE = re.compile(r"^[A-Za-z0-9_]{3,20}$")


@dataclass
class UserRecord:
    username: str
    password: str
    status: str = "active"
    failed_attempts: int = 0


DEFAULT_USERS = {
    "alice": UserRecord(username="alice", password="Password123!"),
    "bob": UserRecord(username="bob", password="CorrectHorse9"),
}


LOGIN_TEMPLATE = """
<!doctype html>
<html lang="en">
<head>
  <meta charset="utf-8">
  <title>Login System</title>
  <style>
    body { font-family: Arial, sans-serif; margin: 3rem auto; max-width: 520px; color: #172026; }
    label { display: block; margin-top: 0.8rem; font-weight: 700; }
    input { width: 100%; padding: 0.7rem; border: 1px solid #b8c3cc; border-radius: 4px; }
    button { margin-top: 1rem; padding: 0.7rem 1rem; border: 0; border-radius: 4px; background: #0f766e; color: white; }
    .message { padding: 0.75rem; background: #f6f8f9; border-left: 3px solid #0f766e; margin-bottom: 1rem; }
    .error { border-left-color: #b91c1c; }
  </style>
</head>
<body>
  <h1>Login System</h1>
  {% if message %}<div class="message {{ 'error' if error else '' }}">{{ message }}</div>{% endif %}
  <form method="post" action="{{ url_for('login') }}">
    <label for="username">Username</label>
    <input id="username" name="username" autocomplete="username">
    <label for="password">Password</label>
    <input id="password" name="password" type="password" autocomplete="current-password">
    <label><input name="remember_me" type="checkbox" value="1" style="width:auto"> Remember me</label>
    <button type="submit">Log in</button>
  </form>
</body>
</html>
"""

DASHBOARD_TEMPLATE = """
<!doctype html>
<html lang="en">
<head><meta charset="utf-8"><title>Dashboard</title></head>
<body>
  <h1>Dashboard</h1>
  <p id="welcome">Welcome, {{ username }}.</p>
  <form method="post" action="{{ url_for('logout') }}"><button type="submit">Logout</button></form>
</body>
</html>
"""


def create_app(testing: bool = False) -> Flask:
    app = Flask(__name__)
    app.secret_key = "assignment2-demo-secret"
    app.config.update(TESTING=testing)
    app.users = {name: UserRecord(**record.__dict__) for name, record in DEFAULT_USERS.items()}  # type: ignore[attr-defined]

    @app.get("/")
    def index():
        if _current_user_is_valid(app):
            return redirect(url_for("dashboard"))
        return render_template_string(LOGIN_TEMPLATE, message=request.args.get("message"), error=request.args.get("error") == "1")

    @app.post("/login")
    def login():
        username = request.form.get("username", "")
        password = request.form.get("password", "")
        validation_error = _validate_input(username, password)
        if validation_error:
            return render_template_string(LOGIN_TEMPLATE, message=validation_error, error=True), 400

        user = app.users.get(username)  # type: ignore[attr-defined]
        if user is None:
            return _reject_unknown_user()
        if user.status != "active":
            return render_template_string(LOGIN_TEMPLATE, message="Account is locked.", error=True), 423
        if user.password != password:
            user.failed_attempts += 1
            if user.failed_attempts >= 3:
                user.status = "locked"
                return render_template_string(LOGIN_TEMPLATE, message="Account is locked after 3 failed attempts.", error=True), 423
            return render_template_string(LOGIN_TEMPLATE, message="Invalid username or password.", error=True), 401

        user.failed_attempts = 0
        session["username"] = user.username
        session["last_active"] = time.time()
        session["remember_me"] = bool(request.form.get("remember_me"))
        return redirect(url_for("dashboard"))

    @app.get("/dashboard")
    def dashboard():
        if not _current_user_is_valid(app):
            session.clear()
            return redirect(url_for("index", message="Please log in.", error="1"))
        session["last_active"] = time.time()
        return render_template_string(DASHBOARD_TEMPLATE, username=session["username"])

    @app.post("/logout")
    def logout():
        session.clear()
        return redirect(url_for("index", message="Logged out."))

    @app.post("/test/reset")
    def reset():
        if not app.config["TESTING"]:
            return "Not found", 404
        app.users = {name: UserRecord(**record.__dict__) for name, record in DEFAULT_USERS.items()}  # type: ignore[attr-defined]
        session.clear()
        return "reset", 200

    return app


def _validate_input(username: str, password: str) -> str | None:
    if not username:
        return "Username is required."
    if not password:
        return "Password is required."
    if not USERNAME_RE.match(username):
        return "Username must be 3-20 characters and use only letters, digits, and underscore."
    if len(password) < 8 or len(password) > 64:
        return "Password must be 8-64 characters."
    return None


def _reject_unknown_user():
    return render_template_string(LOGIN_TEMPLATE, message="Invalid username or password.", error=True), 401


def _current_user_is_valid(app: Flask) -> bool:
    username = session.get("username")
    if not username:
        return False
    user = app.users.get(username)  # type: ignore[attr-defined]
    if user is None or user.status != "active":
        return False
    last_active = session.get("last_active", 0)
    return time.time() - float(last_active) <= SESSION_TIMEOUT_SECONDS


if __name__ == "__main__":
    create_app().run(debug=True, port=5001)

