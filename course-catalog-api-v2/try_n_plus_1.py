"""Show that nested relations are fetched in batches."""
import httpx

URL = "http://localhost:8000/graphql"
login = httpx.post("http://localhost:8000/auth/login", data={"username": "admin@example.com", "password": "admin-demo-password"})
login.raise_for_status()
headers = {"Authorization": f"Bearer {login.json()['access_token']}"}
cases = [
    ("students to enrollments to course", '{ students { enrollments { course { title } } } }'),
    ("enrollments to course and student", '{ enrollments(limit: 6) { course { title } student { name } } }'),
]
for label, query in cases:
    response = httpx.post(URL, json={"query": query}, headers=headers)
    body = response.json()
    print(label, "SQL queries:", response.headers.get("X-SQL-Queries"), "errors:", body.get("errors"))
