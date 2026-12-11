"""REST access matrix using an isolated temporary course."""
from uuid import uuid4
from fastapi.testclient import TestClient
from sqlalchemy import delete

from db import SessionLocal
from main import app
from models import Course, Enrollment

c = TestClient(app)
course = f"lab9-access-{uuid4().hex}"

def token(email, password):
    response = c.post("/auth/login", data={"username": email, "password": password})
    response.raise_for_status()
    return response.json()["access_token"]


roles = {
    "anonymous": None,
    "student": token("aigerim@example.com", "aigerim-demo-pass"),
    "admin": token("admin@example.com", "admin-demo-password"),
}
rows = [
    ("GET /courses", "GET", "/courses", None, (200, 200, 200)),
    ("GET /me", "GET", "/me", None, (401, 200, 200)),
    ("GET /enrollments", "GET", "/enrollments", None, (401, 403, 200)),
    ("POST /enrollments self", "POST", "/enrollments", {"courseId": course, "studentId": 1}, (401, 201, None)),
    ("POST /enrollments other", "POST", "/enrollments", {"courseId": course, "studentId": 2}, (401, 403, 201)),
]


def clean():
    with SessionLocal.begin() as db:
        db.execute(delete(Enrollment).where(Enrollment.course_id == course))


with SessionLocal.begin() as db:
    db.add(Course(id=course, title="Lab 9 access probe", description="Temporary test course", credits=1, is_elective=False, likes=0, level="beginner"))

passed = total = 0
try:
    for title, method, path, body, expected in rows:
        results = []
        for (role, auth), want in zip(roles.items(), expected):
            if want is None:
                results.append("-")
                continue
            clean()
            headers = {"Authorization": f"Bearer {auth}"} if auth else {}
            got = c.request(method, path, json=body, headers=headers).status_code
            total += 1
            passed += got == want
            results.append(str(got) if got == want else f"{got} (want {want})")
        print(f"{title:<27} " + " | ".join(results))
finally:
    clean()
    with SessionLocal.begin() as db:
        db.execute(delete(Course).where(Course.id == course))
print(f"{passed} of {total} as expected")
