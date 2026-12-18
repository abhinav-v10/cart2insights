"""Database connection helpers.

Used by the notebooks, the loading script and the Streamlit app, so the connection
logic lives in ONE place. Credentials are read from the .env file (never hardcoded).

Main choice: MySQL. If MySQL cannot be reached (wrong password, server stopped) we
fall back to a local SQLite file with the same tables, so the project still runs.
"""
import os
from pathlib import Path

from dotenv import load_dotenv
from sqlalchemy import create_engine, event, text

PROJECT_FOLDER = Path(__file__).resolve().parent.parent
SQLITE_FILE = PROJECT_FOLDER / "data" / "cart2insights_local.db"


def read_settings():
    """Read the database settings from the .env file in the project folder."""
    load_dotenv(PROJECT_FOLDER / ".env")
    return {
        "host": os.getenv("DB_HOST", "localhost"),
        "port": os.getenv("DB_PORT", "3306"),
        "user": os.getenv("DB_USER", "root"),
        "password": os.getenv("DB_PASSWORD", ""),
        "name": os.getenv("DB_NAME", "cart2insights"),
    }


def build_mysql_url(settings, with_database):
    """Build the SQLAlchemy URL for MySQL (optionally including the database name)."""
    url = "mysql+pymysql://{user}:{password}@{host}:{port}".format(**{
        key: settings[key] for key in ("user", "password", "host", "port")
    })
    if with_database:
        url = url + "/" + settings["name"]
    return url


def create_mysql_engine():
    """Connect to MySQL, create the database if it does not exist, and return an engine to it."""
    settings = read_settings()

    # Step 1: connect to the server (no database yet) and create our database
    server_engine = create_engine(build_mysql_url(settings, with_database=False))
    with server_engine.connect() as connection:
        connection.execute(text("CREATE DATABASE IF NOT EXISTS " + settings["name"]))
        connection.commit()
    server_engine.dispose()

    # Step 2: connect to our database
    return create_engine(build_mysql_url(settings, with_database=True), pool_pre_ping=True)


def create_sqlite_engine():
    """Return an engine for the local SQLite fallback file (foreign keys switched on)."""
    engine = create_engine("sqlite:///" + SQLITE_FILE.as_posix())

    @event.listens_for(engine, "connect")
    def turn_on_foreign_keys(dbapi_connection, connection_record):
        """SQLite ignores foreign keys unless we ask for them on every new connection."""
        dbapi_connection.execute("PRAGMA foreign_keys=ON")

    return engine


def get_engine():
    """Return a database engine: MySQL if it works, otherwise the SQLite fallback."""
    try:
        engine = create_mysql_engine()
        with engine.connect() as connection:
            connection.execute(text("SELECT 1"))
        return engine
    except Exception as error:
        print("WARNING: could not use MySQL (" + type(error).__name__ + "). "
              "Check DB_USER / DB_PASSWORD in your .env file. Using the local SQLite fallback instead.")
        return create_sqlite_engine()


def database_name(engine):
    """Return a short label for the database in use, e.g. 'MySQL' or 'SQLite (fallback)'."""
    if engine.dialect.name == "mysql":
        return "MySQL"
    return "SQLite (fallback)"
