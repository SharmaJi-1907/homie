from contextlib import asynccontextmanager
from pathlib import Path

from fastapi import FastAPI
from fastapi.staticfiles import StaticFiles

from app.api import nodes
from app.config import Settings, load_settings
from app.db.session import make_engine, prepare_storage

STATIC_DIR = Path(__file__).parent / "static"


@asynccontextmanager
async def lifespan(app: FastAPI):
    prepare_storage(app.state.settings, app.state.engine)
    yield
    app.state.engine.dispose()


def create_app(settings: Settings | None = None) -> FastAPI:
    """Build the app. Touches no files until it starts."""
    settings = settings or load_settings()
    docs = settings.api_docs
    app = FastAPI(
        title="Homie",
        version="0.1.0",
        lifespan=lifespan,
        docs_url="/docs" if docs else None,
        redoc_url="/redoc" if docs else None,
    )
    app.state.settings = settings
    app.state.engine = make_engine(settings)

    @app.get("/api/health")
    def health():
        return {"status": "ok"}

    app.include_router(nodes.router)
    app.mount("/photos", StaticFiles(directory=settings.photo_dir, check_dir=False), name="photos")
    # Last, so it only catches what the API and photo routes did not.
    app.mount("/", StaticFiles(directory=STATIC_DIR, html=True), name="web")
    return app


app = create_app()
