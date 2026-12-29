from fastapi import APIRouter, Depends
from sqlmodel import Session

from app.database import get_session
from app.helper_tools.security import get_current_user
from app.models import User
from app.schemas import TokenResponse, UserLogin, UserRead, UserRegister
from app.services import auth as auth_service

router = APIRouter(prefix="/api/auth", tags=["Auth"])


@router.post("/register", response_model=UserRead, status_code=201)
def register(user_in: UserRegister, session: Session = Depends(get_session)):
    """Register a new customer account."""
    return auth_service.register_user(session=session, user_in=user_in)


@router.post("/login", response_model=TokenResponse)
def login(credentials: UserLogin, session: Session = Depends(get_session)):
    """Authenticate and return an access token."""
    return auth_service.login_user(session=session, credentials=credentials)


@router.get("/me", response_model=UserRead)
def me(current_user: User = Depends(get_current_user)):
    """Return the currently authenticated user."""
    return current_user
