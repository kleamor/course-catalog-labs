"""Manual API checks for validation and database constraint errors.

Run the server first, then execute: python try_errors.py
"""

import httpx


base_url = "http://127.0.0.1:8000"
token_response = httpx.post(f"{base_url}/auth/login", data={"username": "admin@example.com", "password": "admin-demo-password"})
token_response.raise_for_status()
headers = {"Authorization": f"Bearer {token_response.json()['access_token']}"}
requests = [
    ("Invalid student", "POST", "/students", {"name": "A", "email": "bad"}, 422),
    ("Unknown course", "POST", "/enrollments", {"courseId": "missing", "studentId": 1}, 404),
    ("Unknown student", "POST", "/enrollments", {"courseId": "ai-integration", "studentId": 999999}, 404),
    ("Duplicate enrollment", "POST", "/enrollments", {"courseId": "ai-integration", "studentId": 1}, 409),
    ("Bad pagination", "GET", "/courses?page=0", None, 422),
]

passed = 0
for title, method, path, payload, want in requests:
    response = httpx.request(method, f"{base_url}{path}", json=payload, headers=headers)
    ok = response.status_code == want
    passed += ok
    print(f"{'ok  ' if ok else 'FAIL'} {title}: {response.status_code}")
print(f"{passed} of {len(requests)} as expected")
