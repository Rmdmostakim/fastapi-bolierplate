from fastapi import FastAPI
from core.logger import log
from core.config import config
from app.http.middleware.cors import setup_cors
from app.http.middleware.ratelimit import RateLimitMiddleware
from routes import api
from core.cache import Cache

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
    # Root endpoint
    # -------------------------
    @app.get("/")
    def read_root():
        log.info("Root endpoint called")
        Cache.remember("root_message", ttl=60, callback=lambda: {"Hello": "World"})
        return Cache.get("root_message")


    return app
