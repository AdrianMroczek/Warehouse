from contextlib import asynccontextmanager

from fastapi import FastAPI
from fastapi.staticfiles import StaticFiles

from app.database import create_db_and_tables
from app.routers import admin, client, employee, ui
from app.routers.client import order_product  # noqa: F401


@asynccontextmanager
async def lifespan(app: FastAPI):
    """Create database and tables on startup."""
    create_db_and_tables()
    yield


app = FastAPI(
    title="Warehouse Management API",
    lifespan=lifespan,
)
app.mount("/static", StaticFiles(directory="app/static"), name="static")

app.include_router(admin.router)
app.include_router(client.router)
app.include_router(employee.router)
app.include_router(ui.router)
