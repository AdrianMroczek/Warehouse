from fastapi import HTTPException
from sqlalchemy.exc import IntegrityError
from sqlmodel import Session, select

from app.config import settings
from app.helper_tools.security import (
    create_access_token,
    hash_password,
    verify_password,
)
from app.models import User, UserRole
from app.schemas import UserLogin, UserRegister


def register_user(session: Session, user_in: UserRegister) -> User:
    """Register a new customer account."""
    email = user_in.email.strip().lower()
    if not email:
        raise HTTPException(status_code=422, detail="Email cannot be empty")
    if session.exec(select(User).where(User.email == email)).first():
        raise HTTPException(status_code=409, detail="Email already registered")

    user = User(
        email=email,
        password_hash=hash_password(user_in.password),
        role=UserRole.CUSTOMER,
    )
    session.add(user)
    try:
        session.commit()
    except IntegrityError as exc:
        session.rollback()
        raise HTTPException(status_code=409, detail="Email already registered") from exc
    session.refresh(user)
    return user


def login_user(session: Session, credentials: UserLogin) -> dict[str, str]:
    """Authenticate a user and return a JWT access token."""
    email = credentials.email.strip().lower()
    user = session.exec(select(User).where(User.email == email)).first()
    if (
        not user
        or not user.is_active
        or not verify_password(credentials.password, user.password_hash)
    ):
        raise HTTPException(status_code=401, detail="Invalid email or password")

    access_token = create_access_token(user_id=user.id, role=user.role)
    return {"access_token": access_token, "token_type": "bearer"}


def bootstrap_admin(session: Session) -> None:
    """Create the initial admin account from settings if configured and missing."""
    if not settings.warehouse_admin_email or not settings.warehouse_admin_password:
        return

    email = settings.warehouse_admin_email.strip().lower()
    if not email:
        return
    if session.exec(select(User).where(User.email == email)).first():
        return

    admin = User(
        email=email,
        password_hash=hash_password(settings.warehouse_admin_password),
        role=UserRole.ADMIN,
    )
    session.add(admin)
    session.commit()
