from sqlalchemy import create_engine
from sqlalchemy.orm import Session, sessionmaker

from infrastructure.database.models.base import Base

import os


DATABASE_URL = os.getenv(
    "DATABASE_URL", "postgresql+psycopg2://iam_user:iam_password@localhost:5432/iam_db"
)

engine = create_engine(DATABASE_URL)

SessionFactory = sessionmaker(engine)


def init_db() -> None:
    Base.metadata.create_all(bind=engine)
