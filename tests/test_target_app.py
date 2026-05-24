from target_app import create_app


def test_successful_login_redirects_to_dashboard():
    app = create_app(testing=True)
    client = app.test_client()

    response = client.post("/login", data={"username": "alice", "password": "Password123!"}, follow_redirects=True)

    assert response.status_code == 200
    assert b"Dashboard" in response.data
    assert b"Welcome, alice" in response.data


def test_invalid_credentials_are_rejected():
    app = create_app(testing=True)
    client = app.test_client()

    response = client.post("/login", data={"username": "alice", "password": "WrongPass9"})

    assert response.status_code == 401
    assert b"Invalid username or password" in response.data


def test_input_boundaries_are_enforced():
    app = create_app(testing=True)
    client = app.test_client()

    too_short_user = client.post("/login", data={"username": "al", "password": "Password123!"})
    too_short_password = client.post("/login", data={"username": "alice", "password": "short"})

    assert too_short_user.status_code == 400
    assert b"Username must be 3-20" in too_short_user.data
    assert too_short_password.status_code == 400
    assert b"Password must be 8-64" in too_short_password.data


def test_three_failed_logins_lock_account():
    app = create_app(testing=True)
    client = app.test_client()

    for _ in range(2):
        response = client.post("/login", data={"username": "alice", "password": "WrongPass9"})
        assert response.status_code == 401

    third = client.post("/login", data={"username": "alice", "password": "WrongPass9"})
    valid_after_lock = client.post("/login", data={"username": "alice", "password": "Password123!"})

    assert third.status_code == 423
    assert b"locked after 3 failed attempts" in third.data
    assert valid_after_lock.status_code == 423
    assert b"Account is locked" in valid_after_lock.data


def test_logout_blocks_dashboard_access():
    app = create_app(testing=True)
    client = app.test_client()

    client.post("/login", data={"username": "alice", "password": "Password123!"})
    logout = client.post("/logout", follow_redirects=True)
    dashboard = client.get("/dashboard", follow_redirects=True)

    assert logout.status_code == 200
    assert b"Logged out" in logout.data
    assert b"Please log in" in dashboard.data


def test_expired_session_redirects_to_login():
    app = create_app(testing=True)
    client = app.test_client()

    client.post("/login", data={"username": "alice", "password": "Password123!"})
    with client.session_transaction() as session:
        session["last_active"] = 0

    response = client.get("/dashboard", follow_redirects=True)

    assert b"Please log in" in response.data
    assert b"Login System" in response.data

