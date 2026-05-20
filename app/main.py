"""
FastAPI application entry point
"""

from fastapi import FastAPI

from fastapi.middleware.cors import CORSMiddleware

from app.config import settings

from app.database import create_tables

from app.routes.auth import (
    router as auth_router
)
from app.routes.category import (
    router as category_router
)


app = FastAPI(
    title=settings.app_name,
    version="1.0.0",
    debug=settings.debug
)


app.add_middleware(
    CORSMiddleware,

    allow_origins=[
        "http://localhost:3000",
        "http://127.0.0.1:3000",
    ],

    allow_credentials=True,

    allow_methods=["*"],

    allow_headers=["*"],
)


@app.on_event("startup")
def startup():
    """
    Initialize application
    """

    create_tables()


app.include_router(auth_router)
app.include_router(category_router)


@app.get("/", tags=["root"])
def read_root():

    return {
        "message": f"Welcome to {settings.app_name}",
        "docs": "/docs"
    }


@app.get("/health", tags=["health"])
def health_check():

    return {
        "status": "ok"
    }


if __name__ == "__main__":

    import uvicorn

    uvicorn.run(
        "app.main:app",
        host="0.0.0.0",
        port=8000,
        reload=True
    )