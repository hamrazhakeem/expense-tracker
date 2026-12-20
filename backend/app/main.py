from fastapi import FastAPI

from app.api import constants, health, template


def create_app() -> FastAPI:
    app = FastAPI(title="Expense Tracker API")
    app.include_router(health.router)
    app.include_router(constants.router)
    app.include_router(template.router)
    return app


app = create_app()