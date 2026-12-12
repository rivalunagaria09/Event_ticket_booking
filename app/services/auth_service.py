"""Register and log in users."""
from sqlalchemy import select
from sqlalchemy.orm import Session

from app import config
from app.errors import ConflictError, UnauthorizedError
from app.models import ROLE_ADMIN, ROLE_USER, User
from app.schemas import LoginRequest, RegisterRequest
from app.security import create_access_token, hash_password, verify_password


def register_user(db: Session, data: RegisterRequest) -> User:
    if db.scalar(select(User).where(User.email == data.email)):
        raise ConflictError("An account with this email already exists")
    role = ROLE_ADMIN if data.email in config.admin_emails() else ROLE_USER
    user = User(email=data.email, full_name=data.full_name,
                password_hash=hash_password(data.password), role=role)
    db.add(user)
    db.commit()
    return user


def login_user(db: Session, data: LoginRequest) -> tuple[str, User]:
    user = db.scalar(select(User).where(User.email == data.email))
    # Same message for "no such user" and "wrong password" so attackers learn nothing.
    if user is None or not verify_password(data.password, user.password_hash):
        raise UnauthorizedError("Invalid email or password")
    return create_access_token(user.id), user
