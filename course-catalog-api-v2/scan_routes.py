"""Discover REST routes from OpenAPI and show anonymous access."""
from fastapi.testclient import TestClient
from main import app

c = TestClient(app)
schema = c.get("/openapi.json").json()


def sample(path: str) -> str:
    return path.replace("{course_id}", "api-design").replace("{student_id}", "1")


print(f"{'route':<38} anonymous")
open_routes = []
for path, methods in schema["paths"].items():
    if path.startswith("/graphql"):
        continue
    for method in methods:
        if method not in ("get", "post", "put", "patch", "delete"):
            continue
        operation = methods[method]
        # Avoid executing state-changing calls; OpenAPI security metadata is the probe.
        if method == "get":
            status = c.get(sample(path)).status_code
            verdict = str(status)
            opened = status not in (401, 403)
        else:
            secured = bool(operation.get("security"))
            verdict = "auth required" if secured else "open (schema)"
            opened = not secured
        label = f"{method.upper()} {path}"
        print(f"{label:<38} {verdict}")
        if opened:
            open_routes.append(label)
print(f"Open without token ({len(open_routes)}): {', '.join(open_routes)}")
