from fastapi import APIRouter, Depends, Request
from fastapi.responses import HTMLResponse
from fastapi.templating import Jinja2Templates
from sqlmodel import Session, select

from app.database import get_session
from app.models import Product

router = APIRouter(tags=["UI"])
templates = Jinja2Templates(directory="app/templates")


@router.get("/", response_class=HTMLResponse)
def read_root(request: Request, session: Session = Depends(get_session)):
    """Render the main page with product listings."""
    products = session.exec(select(Product).where(Product.is_active)).all()
    return templates.TemplateResponse(
        "index.html", {"request": request, "products": products}
    )
