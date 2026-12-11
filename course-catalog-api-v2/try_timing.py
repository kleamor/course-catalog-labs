"""Compare failed-login times without exposing account existence."""
from statistics import median
from time import perf_counter

from fastapi.testclient import TestClient
from main import app

c = TestClient(app)
print("wrong password, 40 requests per case")
for title, email in [("unknown e-mail", "missing@example.com"), ("known e-mail", "aigerim@example.com")]:
    samples = []
    for _ in range(40):
        start = perf_counter()
        response = c.post("/auth/login", data={"username": email, "password": "wrong-password"})
        assert response.status_code == 401
        samples.append((perf_counter() - start) * 1000)
    print(f"{title:<17} median {median(samples):.1f} ms")
