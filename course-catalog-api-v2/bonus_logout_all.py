"""Bonus 3: a token issued before logout-all is revoked immediately."""
from fastapi.testclient import TestClient
from sqlalchemy import select

from db import SessionLocal
from main import app
from models import User

client = TestClient(app)
email = "aigerim@example.com"


def login() -> str:
    response = client.post("/auth/login", data={"username": email, "password": "aigerim-demo-pass"})
    assert response.status_code == 200
    return response.json()["access_token"]


with SessionLocal() as db:
    original = db.scalar(select(User.token_version).where(User.email == email))

try:
    old_token = login()
    old_header = {"Authorization": f"Bearer {old_token}"}
    before = client.get("/me", headers=old_header)
    logout = client.post("/auth/logout-all", headers=old_header)
    revoked = client.get("/me", headers=old_header)
    new_token = login()
    new_header = {"Authorization": f"Bearer {new_token}"}
    renewed = client.get("/me", headers=new_header)
    assert (before.status_code, logout.status_code, revoked.status_code, renewed.status_code) == (200, 204, 401, 200)
    assert client.post("/auth/logout-all", headers=old_header).status_code == 401
    print("old token: 200 -> logout-all: 204 -> old token: 401 -> new token: 200")
finally:
    with SessionLocal.begin() as db:
        user = db.scalar(select(User).where(User.email == email))
        user.token_version = original
