from contextlib import asynccontextmanager
from fastapi import FastAPI
from app.database.connection import init_db
from app.api.routes.repositories import router

@asynccontextmanager
async def lifespan(app: FastAPI):
    init_db()
    yield

app = FastAPI(
    title= "Autonomous Software Engineering Intelligence System",
    description="Repository Intelligence API",
    version = "1.0.0",
    lifespan=lifespan
)

app.include_router(router)

@app.get("/")
def root():
    return {
        "message": "Repository Intelligence API is running"
    }
    