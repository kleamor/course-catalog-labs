"""Six login checks for Lab 9; run with the database seeded."""
from fastapi.testclient import TestClient
from main import app

c = TestClient(app)


def login(email: str, password: str):
    return c.post("/auth/login", data={"username": email, "password": password})


good = login("aigerim@example.com", "aigerim-demo-pass")
token = good.json().get("access_token") if good.status_code == 200 else None
checks = [
    ("correct login", good.status_code == 200 and good.json().get("token_type") == "bearer"),
    ("wrong password", login("aigerim@example.com", "wrong").status_code == 401),
    ("unknown email", login("unknown@example.com", "wrong").status_code == 401),
    ("me anonymous", c.get("/me").status_code == 401),
    ("me with token", token is not None and c.get("/me", headers={"Authorization": f"Bearer {token}"}).json().get("email") == "aigerim@example.com"),
    ("me with garbage", c.get("/me", headers={"Authorization": "Bearer garbage"}).status_code == 401),
]
for title, ok in checks:
    print(f"{'ok  ' if ok else 'FAIL'} {title}")
print(f"{sum(ok for _, ok in checks)} of {len(checks)} as expected")
