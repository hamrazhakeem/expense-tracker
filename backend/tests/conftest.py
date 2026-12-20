import pytest
from alembic import command
from alembic.config import Config
from sqlalchemy import create_engine
from sqlalchemy.engine import make_url
from sqlalchemy.orm import Session

from app.config import get_settings

TEST_DB = "expense_test"


@pytest.fixture(scope="session")
def migrated_url():
    """A throwaway database migrated to head. Needs the local Postgres (docker compose up)."""
    base = make_url(get_settings().database_url)
    admin = create_engine(base, isolation_level="AUTOCOMMIT")
    with admin.connect() as conn:
        conn.exec_driver_sql(f"DROP DATABASE IF EXISTS {TEST_DB}")
        conn.exec_driver_sql(f"CREATE DATABASE {TEST_DB}")
    url = base.set(database=TEST_DB).render_as_string(hide_password=False)
    cfg = Config("alembic.ini")
    cfg.set_main_option("sqlalchemy.url", url.replace("%", "%%"))
    command.upgrade(cfg, "head")
    yield url, cfg
    with admin.connect() as conn:
        conn.exec_driver_sql(f"DROP DATABASE IF EXISTS {TEST_DB} WITH (FORCE)")
    admin.dispose()


@pytest.fixture
def session(migrated_url):
    url, _ = migrated_url
    engine = create_engine(url)
    with Session(engine) as s:
        yield s
        s.rollback()
    engine.dispose()