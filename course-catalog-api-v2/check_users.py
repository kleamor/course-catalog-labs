from sqlalchemy import select

from db import SessionLocal
from models import User
from security import password_hash
from seed_users import USERS

with SessionLocal() as db:
    users = list(db.scalars(select(User).order_by(User.email)))

by_email = {user.email: user for user in users}
checks = [
    ("4 users in the table", len(users) == 4),
    ("every hash is argon2id", all(user.password_hash.startswith("$argon2id$") for user in users)),
    ("roles and student links", all(email in by_email and (by_email[email].role, by_email[email].student_id) == (role, student_id) for email, role, student_id, _ in USERS)),
    ("passwords match their hashes", all(email in by_email and password_hash.verify(password, by_email[email].password_hash) for email, _, _, password in USERS)),
]
for label, passed in checks:
    print(f"{'ok  ' if passed else 'FAIL'} {label}")
print(f"{sum(passed for _, passed in checks)} of {len(checks)} as expected")
