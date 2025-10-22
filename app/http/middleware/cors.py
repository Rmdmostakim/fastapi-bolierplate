from starlette.middleware.cors import CORSMiddleware
from fastapi import FastAPI
from core.config import config

def setup_cors(app: FastAPI):
    """
    Add CORS middleware to the FastAPI app using configuration.
    """
    app.add_middleware(
        CORSMiddleware,
        allow_origins=config("cors.origins", ["*"]),
        allow_methods=config("cors.methods", ["*"]),
        allow_headers=config("cors.headers", ["*"]),
        allow_credentials=config("cors.allow_credentials", True),
    )
