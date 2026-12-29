from contextlib import asynccontextmanager

from fastapi import FastAPI
from fastapi.staticfiles import StaticFiles
from sqlmodel import Session

from app.database import create_db_and_tables, engine
from app.routers import admin, auth, client, employee, ui
from app.routers.client import order_product  # noqa: F401
from app.services.auth import bootstrap_admin


@asynccontextmanager
async def lifespan(app: FastAPI):
    """Create database and tables on startup and ensure bootstrap admin exists."""
    create_db_and_tables()
    with Session(engine) as session:
        bootstrap_admin(session)
    yield


app = FastAPI(
    title="Warehouse Management API",
    lifespan=lifespan,
)
app.mount("/static", StaticFiles(directory="app/static"), name="static")

app.include_router(admin.router)
app.include_router(auth.router)
app.include_router(client.router)
app.include_router(employee.router)
app.include_router(ui.router)
