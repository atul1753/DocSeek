from fastapi import FastAPI

from app.api.routes import router

app = FastAPI(
    title="DocSeek",
    description="Semantic search API for enterprise documents",
    version="0.1.0",
)

app.include_router(router)
