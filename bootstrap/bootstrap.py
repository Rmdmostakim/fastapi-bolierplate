from fastapi import FastAPI, Request
from core.logger import log
from core.config import config
from app.http.middleware.cors import setup_cors
from app.http.middleware.ratelimit import RateLimitMiddleware
from routes import api
from core.cache import Cache
from fastapi.responses import FileResponse
from fastapi.templating import Jinja2Templates
from fastapi.staticfiles import StaticFiles
import os
from core.render import view

def create_app() -> FastAPI:
    """Create and configure the FastAPI app instance."""
    app = FastAPI(
        title=config("app.name", "FastAPI App"),
        version=config("app.version", "1.0.0"),
        debug=config("app.debug", False),
    )

    # -------------------------
    # Setup CORS
    # -------------------------
    setup_cors(app)

    # -------------------------
    # Setup Throttle middleware
    # -------------------------
    app.add_middleware(
        RateLimitMiddleware,
        limit=config("app.throttle.limit", 60),
        period=config("app.throttle.period", 60),
    )

    # -------------------------
    # Include API routes
    # -------------------------
    app.include_router(api.router, prefix="/api")

    # -------------------------
    # Mount public static files at /storage/public
    # -------------------------
    public_dir = os.path.join(os.path.dirname(os.path.dirname(__file__)), "storage", "public")
    app.mount("/storage/public", StaticFiles(directory=public_dir), name="storage_public")

    # -------------------------
    # Root endpoint
    # -------------------------
    templates = Jinja2Templates(directory=os.path.join(os.path.dirname(os.path.dirname(__file__)), "resources", "views"))

    @app.get("/")
    def read_root(request: Request):
        log.info("Root endpoint called")
        return view("welcome")(request)

    @app.get("/favicon.ico")
    def favicon():
        favicon_path = os.path.join(
            public_dir,
            "assets", "favicon.ico"
        )
        return FileResponse(favicon_path)

    return app
