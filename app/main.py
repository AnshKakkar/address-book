"""
FastAPI application entry point.

Run with:
    uvicorn app.main:app --reload
"""
from contextlib import asynccontextmanager

from fastapi import FastAPI, Request, status
from fastapi.responses import JSONResponse

from app.api.addresses import router as addresses_router
from app.core.config import get_settings
from app.core.exceptions import AddressNotFoundError
from app.core.logging_config import configure_logging, get_logger
from app.db.session import Base, engine

settings = get_settings()

configure_logging()
log = get_logger(__name__)


@asynccontextmanager
async def lifespan(app: FastAPI):
    """Create database tables on startup."""
    log.info("Starting %s v%s", settings.app_name, settings.app_version)
    Base.metadata.create_all(bind=engine)
    log.info("Database tables ensured.")
    yield
    log.info("Shutting down %s", settings.app_name)


app = FastAPI(
    title=settings.app_name,
    version=settings.app_version,
    description=(
        "A minimal address book API. Create, update, delete addresses, "
        "and search for addresses near a given location."
    ),
    lifespan=lifespan,
)


@app.exception_handler(AddressNotFoundError)
async def address_not_found_handler(request: Request, exc: AddressNotFoundError) -> JSONResponse:
    """Translate AddressNotFoundError into a clean 404 JSON response."""
    log.warning("404 on %s %s: %s", request.method, request.url.path, exc)
    return JSONResponse(
        status_code=status.HTTP_404_NOT_FOUND,
        content={"detail": str(exc)},
    )


@app.get("/", tags=["Health"])
def health_check() -> dict[str, str]:
    """Health check endpoint."""
    return {"ping": "pong", "app": settings.app_name, "version": settings.app_version}


app.include_router(addresses_router, prefix=settings.api_v1_prefix)
