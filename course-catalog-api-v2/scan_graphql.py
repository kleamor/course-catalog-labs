"""Probe GraphQL fields without a token and show field-level denials."""
from fastapi.testclient import TestClient
from main import app

c = TestClient(app)
fields = [
    ("Query.courses", "{ courses(limit: 1) { id } }"),
    ("Query.course", '{ course(id: "api-design") { id } }'),
    ("Query.me", "{ me { email } }"),
    ("Query.students", "{ students { id } }"),
    ("Query.student", '{ student(id: "1") { name } }'),
    ("Query.enrollments", "{ enrollments(limit: 1) { id } }"),
    ("Course.enrollments", '{ course(id: "api-design") { enrollments { id } } }'),
    ("Student.enrollments", '{ student(id: "1") { enrollments { id } } }'),
    ("Student.email", '{ student(id: "1") { email } }'),
    ("Mutation.enroll", 'mutation { enroll(input: {courseId: "nope", studentId: "999"}) { userErrors { code } } }'),
    ("Mutation.likeCourse", 'mutation { likeCourse(id: "nope") { userErrors { code } } }'),
]
print(f"{'field':<23} anonymous")
for name, query in fields:
    answer = c.post("/graphql", json={"query": query}).json()
    errors = answer.get("errors")
    print(f"{name:<23} {errors[0]['message'] if errors else 'open'}")
