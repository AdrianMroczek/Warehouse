from sqlmodel import Session, SQLModel, create_engine

from app.config import settings

engine = create_engine(
    settings.warehouse_database_url, echo=True, connect_args={"timeout": 30}
)


def create_db_and_tables():
    SQLModel.metadata.create_all(engine)


def get_session():
    """Open and close session for each request"""
    with Session(engine) as session:
        yield session


if __name__ == "__main__":
    create_db_and_tables()
