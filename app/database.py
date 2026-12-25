import os
from pathlib import Path

from dotenv import dotenv_values
from sqlalchemy import create_engine, text
from sqlalchemy.engine import URL
from sqlalchemy.orm import DeclarativeBase, sessionmaker


ENV_PATH = Path(__file__).resolve().parents[1] / ".env"

config = {
    **dotenv_values(ENV_PATH, interpolate=False),
    **os.environ
}


DATABASE_URL = URL.create(
    drivername="mysql+pymysql",
    username=config["DB_USER"],
    password=config["DB_PASSWORD"],
    host=config["DB_HOST"],
    port=int(config["DB_PORT"]),
    database=config["DB_NAME"]
)


engine = create_engine(
    DATABASE_URL,
    pool_pre_ping=True,
    pool_recycle=1800,
    echo=False
)


SessionLocal = sessionmaker(
    bind=engine,
    autoflush=False,
    expire_on_commit=False
)


class Base(DeclarativeBase):
    pass


def test_connection():

    with engine.connect() as connection:

        result = connection.execute(
            text("SELECT DATABASE(), CURRENT_USER(), VERSION()")
        )

        database, user, version = result.one()

        print("Database connection successful!")
        print("Database:", database)
        print("User:", user)
        print("MySQL Version:", version)


if __name__ == "__main__":
    test_connection()
