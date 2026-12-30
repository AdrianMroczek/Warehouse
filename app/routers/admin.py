from fastapi import APIRouter, Depends
from sqlmodel import Session

from app.database import get_session
from app.helper_tools.security import require_roles
from app.models import UserRole
from app.services import admin as admin_service

router = APIRouter(
    tags=["Admin"],
    dependencies=[Depends(require_roles(UserRole.ADMIN))],
)


@router.post("/api/seed")
def seed_database(session: Session = Depends(get_session)):
    """Adds exemplary data to the database."""
    return admin_service.seed_database(session)


@router.delete("/api/reset")
def reset_database(session: Session = Depends(get_session)):
    """Deletes all data from the database."""
    return admin_service.reset_database(session)


@router.delete("/api/admin/users/{user_id}", status_code=204)
def delete_user(user_id: int, session: Session = Depends(get_session)):
    """Delete a non-admin user without orders."""
    admin_service.delete_user(session=session, user_id=user_id)
