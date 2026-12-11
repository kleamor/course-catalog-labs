"""Bonus 1 demo: attach /secret only to this in-process test app."""
from fastapi import APIRouter, Depends
from fastapi.testclient import TestClient

from auth import get_current_user
from main import app

protected = APIRouter(dependencies=[Depends(get_current_user)])


@protected.get("/secret")
def secret():
    return {"ok": True}


app.include_router(protected)
client = TestClient(app)
anonymous = client.get("/secret")
login = client.post("/auth/login", data={"username": "aigerim@example.com", "password": "aigerim-demo-pass"})
token = login.json()["access_token"]
signed_in = client.get("/secret", headers={"Authorization": f"Bearer {token}"})
assert anonymous.status_code == 401 and anonymous.headers["www-authenticate"] == "Bearer"
assert signed_in.status_code == 200 and signed_in.json() == {"ok": True}
print("anonymous: 401; signed in: 200; /secret exists only in this demo")
