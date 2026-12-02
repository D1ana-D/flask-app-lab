import pytest
from sqlalchemy import select
from app import create_app, db
from app.users.models import User


@pytest.fixture
def app():
    app = create_app("testing")
    with app.app_context():
        db.create_all()
        yield app
        db.session.remove()
        db.drop_all()


@pytest.fixture
def client(app):
    return app.test_client()


def test_register_and_login_pages_load(client):
    """Перевірка коректного завантаження сторінок реєстрації та входу (Views Tests)."""
    resp_register = client.get("/users/register")
    assert resp_register.status_code == 200
    assert "Реєстрація".encode("utf-8") in resp_register.data

    resp_login = client.get("/users/login")
    assert resp_login.status_code == 200
    assert "Вхід".encode("utf-8") in resp_login.data


def test_user_registration_saves_to_db(app, client):
    """Тестування збереження користувача у БД при реєстрації з хешуванням пароля."""
    response = client.post(
        "/users/register",
        data={
            "username": "testuser",
            "email": "testuser@example.com",
            "password": "password123",
            "confirm_password": "password123",
        },
        follow_redirects=True,
    )
    assert response.status_code == 200
    assert "Account created for testuser!".encode("utf-8") in response.data

    with app.app_context():
        user = db.session.execute(
            select(User).where(User.email == "testuser@example.com")
        ).scalar_one_or_none()
        assert user is not None
        assert user.username == "testuser"
        assert user.password != "password123"
        assert user.check_password("password123") is True


def test_duplicate_user_registration_fails(app, client):
    """Перевірка валідації унікальності email та username при повторній реєстрації."""
    with app.app_context():
        existing = User(username="diana_test", email="diana@example.com", password="")
        existing.set_password("secret123")
        db.session.add(existing)
        db.session.commit()

    response = client.post(
        "/users/register",
        data={
            "username": "diana_test",
            "email": "diana@example.com",
            "password": "password123",
            "confirm_password": "password123",
        },
        follow_redirects=True,
    )
    assert response.status_code == 200
    assert "вже існує".encode("utf-8") in response.data


def test_login_account_protection_and_logout(app, client):
    """Тестування захисту маршрутів (@login_required), входу та виходу користувача."""

    resp_unauth = client.get("/users/account", follow_redirects=True)
    assert resp_unauth.status_code == 200
    assert "Please log in to access this page.".encode("utf-8") in resp_unauth.data

    with app.app_context():
        user = User(username="loginuser", email="login@example.com", password="")
        user.set_password("mypassword")
        db.session.add(user)
        db.session.commit()

    resp_bad_login = client.post(
        "/users/login",
        data={"email": "login@example.com", "password": "wrongpassword"},
        follow_redirects=True,
    )
    assert "Невірний email або пароль!".encode("utf-8") in resp_bad_login.data

    resp_login = client.post(
        "/users/login",
        data={"email": "login@example.com", "password": "mypassword", "remember": True},
        follow_redirects=True,
    )
    assert resp_login.status_code == 200
    assert b"Welcome, loginuser!" in resp_login.data

    resp_users = client.get("/users/")
    assert resp_users.status_code == 200
    assert b"Users List (1)" in resp_users.data

    resp_logout = client.get("/users/logout", follow_redirects=True)
    assert resp_logout.status_code == 200
    assert "Ви успішно вийшли з системи.".encode("utf-8") in resp_logout.data

    resp_after_logout = client.get("/users/account", follow_redirects=True)
    assert "Please log in to access this page.".encode("utf-8") in resp_after_logout.data