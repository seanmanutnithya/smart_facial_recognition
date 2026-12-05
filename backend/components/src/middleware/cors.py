from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware


def setup_cors(app: FastAPI) -> None:
    """Configure Cross-Origin Resource Sharing (CORS) middleware."""
    app.add_middleware(
        CORSMiddleware,
        allow_origins=["*"],  # Restrict to specific client origins in production
        allow_credentials=True,
        allow_methods=["*"],
        allow_headers=["*"],
    )
