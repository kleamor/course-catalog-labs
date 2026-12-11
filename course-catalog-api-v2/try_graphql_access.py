"""Nine GraphQL permission checks."""
from fastapi.testclient import TestClient
from main import app

c = TestClient(app)


def token(email, password):
    return c.post("/auth/login", data={"username": email, "password": password}).json()["access_token"]


student = token("aigerim@example.com", "aigerim-demo-pass")
admin = token("admin@example.com", "admin-demo-password")


def ask(query, auth=None):
    headers = {"Authorization": f"Bearer {auth}"} if auth else {}
    return c.post("/graphql", json={"query": query}, headers=headers)


cases = [
    ("me, no token", "{ me { email role } }", None, lambda r: r.json()["errors"][0]["message"] == "Authentication required"),
    ("me, student", "{ me { email role } }", student, lambda r: r.json()["data"]["me"]["email"] == "aigerim@example.com"),
    ("students, student", "{ students { id } }", student, lambda r: r.json()["errors"][0]["message"] == "Admin role required"),
    ("students, admin", "{ students { id } }", admin, lambda r: len(r.json()["data"]["students"]) >= 3),
    ("other email, student", '{ student(id: "2") { name email } }', student, lambda r: r.json()["data"]["student"]["email"] is None and r.json()["errors"][0]["path"] == ["student", "email"]),
    ("own email, student", '{ student(id: "1") { name email } }', student, lambda r: r.json()["data"]["student"]["email"] == "aigerim@example.com"),
    ("other email, admin", '{ student(id: "2") { email } }', admin, lambda r: r.json()["data"]["student"]["email"] == "daniyar@example.com"),
    ("nested email", '{ enrollments(limit: 4) { student { name email } } }', student, lambda r: any(x["student"]["email"] is None for x in r.json()["data"]["enrollments"])),
    ("bad token", "{ me { email } }", "garbage", lambda r: r.status_code == 401),
]
passed = 0
for title, query, auth, check in cases:
    response = ask(query, auth)
    try:
        ok = check(response)
    except (KeyError, IndexError, TypeError):
        ok = False
    passed += ok
    print(f"{'ok  ' if ok else 'FAIL'} {title}")
print(f"{passed} of {len(cases)} as expected")
