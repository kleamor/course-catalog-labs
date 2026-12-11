"""Bonus 2: verify a weak Argon2 hash upgrades only on successful login."""
from fastapi.testclient import TestClient
from pwdlib import PasswordHash
from pwdlib.hashers.argon2 import Argon2Hasher
from sqlalchemy import select

from db import SessionLocal
from main import app
from models import User

email = "daniyar@example.com"
weak = PasswordHash((Argon2Hasher(time_cost=1, memory_cost=1024, parallelism=1),))
client = TestClient(app)


def stored_hash() -> str:
    with SessionLocal() as db:
        return db.scalar(select(User.password_hash).where(User.email == email))


original = stored_hash()
try:
    with SessionLocal.begin() as db:
        user = db.scalar(select(User).where(User.email == email))
        user.password_hash = weak.hash("daniyar-demo-pass")
    assert "m=1024,t=1,p=1" in stored_hash()
    wrong = client.post("/auth/login", data={"username": email, "password": "wrong"})
    assert wrong.status_code == 401 and "m=1024,t=1,p=1" in stored_hash()
    good = client.post("/auth/login", data={"username": email, "password": "daniyar-demo-pass"})
    upgraded = stored_hash()
    assert good.status_code == 200 and "m=65536,t=3,p=4" in upgraded
    again = client.post("/auth/login", data={"username": email, "password": "daniyar-demo-pass"})
    assert again.status_code == 200 and stored_hash() == upgraded
    print("weak m=1024,t=1,p=1 -> recommended m=65536,t=3,p=4; wrong password unchanged; second login unchanged")
finally:
    with SessionLocal.begin() as db:
        user = db.scalar(select(User).where(User.email == email))
        user.password_hash = original
