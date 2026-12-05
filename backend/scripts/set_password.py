"""Set a real password for a user (fixes the REPLACE_WITH_REAL_HASH placeholders from seed.sql).

Usage:  python -m scripts.set_password admin 'MyStrongPass'
        python -m scripts.set_password teacher1 'AnotherPass' --create "Teacher One" teacher
"""
import sys

from sqlalchemy import select

from config.database import SessionLocal
from models.tables import User
from utils.security import hash_password


def main() -> None:
    if len(sys.argv) < 3:
        sys.exit(__doc__)
    username, password = sys.argv[1], sys.argv[2]
    with SessionLocal() as db:
        user = db.scalar(select(User).where(User.username == username))
        if user is None:
            if "--create" not in sys.argv:
                sys.exit(f"User '{username}' not found (add --create 'Full Name' role to create it)")
            i = sys.argv.index("--create")
            user = User(username=username, full_name=sys.argv[i + 1], role=sys.argv[i + 2],
                        password_hash="")
            db.add(user)
        user.password_hash = hash_password(password)
        db.commit()
        print(f"Password set for {username}")


if __name__ == "__main__":
    main()
