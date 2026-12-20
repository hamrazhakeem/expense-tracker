"""Alembic environment: online migrations only, URL from DATABASE_URL."""
from alembic import context
from sqlalchemy import create_engine

from app.config import get_settings
from app.models import Base

config = context.config

# Tests set sqlalchemy.url explicitly; everything else uses the app settings.
url = config.get_main_option("sqlalchemy.url") or get_settings().database_url

with create_engine(url).connect() as connection:
    context.configure(connection=connection, target_metadata=Base.metadata)
    with context.begin_transaction():
        context.run_migrations()