from fastapi import FastAPI
from contextlib import asynccontextmanager
from app.database import engine, Base
from app.routers import auth, url
from dotenv import load_dotenv
import os

load_dotenv()

@asynccontextmanager
async def lifespan(app: FastAPI):
    # Create all tables on startup
    async with engine.begin() as conn:
        await conn.run_sync(Base.metadata.create_all)
    yield

app = FastAPI(
    title="URL Shortener API",
    description="A production-grade URL shortener with auth, caching, and rate limiting",
    version="1.0.0",
    lifespan=lifespan
)

app.include_router(auth.router)
app.include_router(url.router)

@app.get("/", tags=["Health"])
async def root():
    return {"status": "ok", "message": "URL Shortener API is running"}
