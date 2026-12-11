"""Nine valid and forged token checks."""
import base64
import json
from datetime import datetime, timedelta, timezone

import jwt
from fastapi.testclient import TestClient

from config import settings
from main import app
from db import SessionLocal
from models import User
from security import ISSUER

c = TestClient(app)
now = datetime.now(timezone.utc)
with SessionLocal() as db:
    version = db.get(User, 2).token_version
claims = {"sub": "2", "ver": version, "iss": ISSUER, "iat": now, "exp": now + timedelta(minutes=15)}


def encode(**overrides):
    return jwt.encode({**claims, **overrides}, settings.secret_key, algorithm="HS256")


def b64(value):
    return base64.urlsafe_b64encode(json.dumps(value, separators=(",", ":")).encode()).rstrip(b"=").decode()


valid = encode()
header, _, signature = valid.split(".")
as_admin = {"sub": "1", "iss": ISSUER, "exp": int((now + timedelta(minutes=15)).timestamp())}
cases = [
    ("valid token", valid, 200),
    ("expired", encode(exp=now - timedelta(minutes=1)), 401),
    ("signed with another key", jwt.encode(claims, "x" * 32, algorithm="HS256"), 401),
    ("another issuer", encode(iss="evil"), 401),
    ("no exp", jwt.encode({k: v for k, v in claims.items() if k != "exp"}, settings.secret_key, algorithm="HS256"), 401),
    ("sub is not a number", encode(sub="abc"), 401),
    ("sub of a missing user", encode(sub="999"), 401),
    ("payload edited, old signature", f"{header}.{b64(as_admin)}.{signature}", 401),
    ("alg none, no signature", f"{b64({'alg': 'none', 'typ': 'JWT'})}.{b64(as_admin)}.", 401),
]
passed = 0
for title, token, want in cases:
    got = c.get("/me", headers={"Authorization": f"Bearer {token}"}).status_code
    ok = got == want
    passed += ok
    print(f"{'ok  ' if ok else 'FAIL'} {title}: {got}")
print(f"{passed} of {len(cases)} as expected")
