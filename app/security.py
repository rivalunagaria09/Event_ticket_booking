"""Password hashing (bcrypt) and JWT creation / checking."""
from datetime import datetime, timedelta, timezone

import bcrypt
import jwt

from app import config
from app.errors import UnauthorizedError

ALGORITHM = "HS256"


def hash_password(password: str) -> str:
    return bcrypt.hashpw(password.encode("utf-8"), bcrypt.gensalt()).decode("utf-8")


def verify_password(password: str, password_hash: str) -> bool:
    try:
        return bcrypt.checkpw(password.encode("utf-8"), password_hash.encode("utf-8"))
    except ValueError:
        return False


def create_access_token(user_id: int) -> str:
    expires = datetime.now(timezone.utc) + timedelta(minutes=config.token_minutes())
    return jwt.encode({"sub": str(user_id), "exp": expires}, config.secret_key(), algorithm=ALGORITHM)


def decode_access_token(token: str) -> int:
    """Return the user id inside the token, or raise UnauthorizedError."""
    try:
        payload = jwt.decode(token, config.secret_key(), algorithms=[ALGORITHM])
        return int(payload["sub"])
    except (jwt.PyJWTError, KeyError, ValueError):
        raise UnauthorizedError("Invalid or expired token")
