import os

os.environ["DATABASE_URI"] = "sqlite:///:memory:"

import pytest

from app import app
from config import db


@pytest.fixture(autouse=True)
def database():
    with app.app_context():
        db.create_all()
        yield
        db.session.remove()
        db.drop_all()


def signup(username):
    client = app.test_client()
    response = client.post("/signup", json={
        "username": username, "password": "secret123", "password_confirmation": "secret123"})
    assert response.status_code == 201
    return client


EXPENSE = {"title": "Lunch", "amount": 250, "category": "food"}


def test_auth_flow():
    client = signup("amina")
    assert client.get("/check_session").json["username"] == "amina"
    assert client.delete("/logout").status_code == 204
    assert client.get("/check_session").status_code == 401
    bad = client.post("/login", json={"username": "amina", "password": "wrong"})
    assert bad.status_code == 401
    good = client.post("/login", json={"username": "amina", "password": "secret123"})
    assert good.status_code == 200


def test_duplicate_username_rejected():
    signup("amina")
    response = app.test_client().post("/signup", json={
        "username": "amina", "password": "secret123", "password_confirmation": "secret123"})
    assert response.status_code == 422


def test_crud_and_pagination():
    client = signup("amina")
    for _ in range(3):
        assert client.post("/expenses", json=EXPENSE).status_code == 201
    page = client.get("/expenses?page=2&per_page=2").json
    assert (page["total"], page["total_pages"], len(page["expenses"])) == (3, 2, 1)
    assert client.patch("/expenses/1", json={"amount": 300}).json["amount"] == 300
    assert client.patch("/expenses/1", json={"amount": -1}).status_code == 422
    assert client.delete("/expenses/1").status_code == 204
    assert client.get("/expenses/1").status_code == 404


def test_users_cannot_touch_each_others_data():
    owner, other = signup("amina"), signup("baraka")
    owner.post("/expenses", json=EXPENSE)
    assert other.get("/expenses").json["total"] == 0
    assert other.get("/expenses/1").status_code == 403
    assert other.patch("/expenses/1", json={"title": "x"}).status_code == 403
    assert other.delete("/expenses/1").status_code == 403
    assert app.test_client().get("/expenses").status_code == 401
    assert app.test_client().post("/expenses", json=EXPENSE).status_code == 401
