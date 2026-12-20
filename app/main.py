from contextlib import asynccontextmanager

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app.api.routes import (
    appointments,
    auth,
    doctors,
    documents,
    medical_records,
    medications,
    patients,
)
from app.config import settings
from app.core.error_handlers import register_exception_handlers
from app.core.logging import RequestContextMiddleware, configure_logging
from app.database import init_db

configure_logging()


@asynccontextmanager
async def lifespan(app: FastAPI):
    await init_db()
    yield


def create_app() -> FastAPI:
    app = FastAPI(
        title=settings.APP_NAME,
        version="1.0.0",
        docs_url="/docs",
        redoc_url="/redoc",
        openapi_url="/openapi.json",
        lifespan=lifespan,
    )

    app.add_middleware(RequestContextMiddleware)
    app.add_middleware(
        CORSMiddleware,
        allow_origins=settings.CORS_ORIGINS,
        allow_credentials=False,
        allow_methods=["*"],
        allow_headers=["*"],
    )

    register_exception_handlers(app)

    api_prefix = settings.API_V1_PREFIX
    app.include_router(auth.router, prefix=api_prefix)
    app.include_router(doctors.router, prefix=api_prefix)
    app.include_router(patients.router, prefix=api_prefix)
    app.include_router(appointments.router, prefix=api_prefix)
    app.include_router(medical_records.router, prefix=api_prefix)
    app.include_router(documents.router, prefix=api_prefix)
    app.include_router(medications.router, prefix=api_prefix)

    @app.get("/health", tags=["health"])
    def health() -> dict:
        return {"status": "ok"}

    return app


app = create_app()
