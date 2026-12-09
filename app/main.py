import logging
from logging.handlers import RotatingFileHandler
from pathlib import Path

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import FileResponse

from app.config import BASE_DIR, settings
from app.database import Base, engine
from app.routers import equipos, tickets


def configurar_logging() -> None:
    nivel = getattr(logging, settings.LOG_LEVEL, logging.INFO)
    formato = logging.Formatter(
        "%(asctime)s | %(levelname)-8s | %(name)s | %(message)s"
    )

    root_logger = logging.getLogger()
    root_logger.setLevel(nivel)
    root_logger.handlers.clear()

    console_handler = logging.StreamHandler()
    console_handler.setFormatter(formato)
    root_logger.addHandler(console_handler)

    settings.LOG_DIR.mkdir(parents=True, exist_ok=True)
    log_path = settings.LOG_DIR / settings.LOG_FILE
    file_handler = RotatingFileHandler(
        log_path,
        maxBytes=settings.LOG_MAX_BYTES,
        backupCount=settings.LOG_BACKUP_COUNT,
        encoding="utf-8",
    )
    file_handler.setFormatter(formato)
    root_logger.addHandler(file_handler)


configurar_logging()
logger = logging.getLogger(__name__)

Base.metadata.create_all(bind=engine)

STATIC_INDEX = BASE_DIR / "static" / "index.html"

app = FastAPI(
    title=settings.APP_TITLE,
    description="API REST para inventario de equipos TI e historial de tickets/mantenimientos.",
    version=settings.APP_VERSION,
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(equipos.router)
app.include_router(tickets.router)


@app.get("/", include_in_schema=False)
def serve_frontend():
    if STATIC_INDEX.exists():
        return FileResponse(STATIC_INDEX)
    return {
        "proyecto": settings.APP_TITLE,
        "docs": "/docs",
        "health": "/health",
    }


@app.get("/health", tags=["Sistema"])
def health_check():
    logger.debug("Health check consultado")
    return {"status": "ok"}
