from fastapi import APIRouter, Depends, HTTPException, Request
from fastapi.responses import RedirectResponse
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select
from app.database import get_db
from app.models import URL, User
from app.schemas import URLCreate, URLResponse, URLStats
from app.utils.shortener import generate_short_code
from app.utils.rate_limiter import rate_limit
from app.cache import get_cached_url, set_cached_url, delete_cached_url
from app.routers.auth import get_current_user
import os

router = APIRouter(tags=["URLs"])

BASE_URL = os.getenv("BASE_URL", "http://localhost:8000")

@router.post("/shorten", response_model=URLResponse, status_code=201)
async def shorten_url(
    payload: URLCreate,
    request: Request,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user),
    _: None = Depends(rate_limit)
):
    # Use custom code if provided, otherwise generate one
    short_code = payload.custom_code or generate_short_code()

    # Check code not already taken
    result = await db.execute(select(URL).where(URL.short_code == short_code))
    if result.scalar_one_or_none():
        raise HTTPException(status_code=400, detail="Short code already in use")

    url = URL(
        original_url=str(payload.original_url),
        short_code=short_code,
        owner_id=current_user.id
    )
    db.add(url)
    await db.commit()
    await db.refresh(url)

    await set_cached_url(short_code, str(payload.original_url))

    return URLResponse(
        short_code=url.short_code,
        original_url=url.original_url,
        short_url=f"{BASE_URL}/{url.short_code}",
        click_count=url.click_count,
        created_at=url.created_at
    )

@router.get("/stats/{short_code}", response_model=URLStats)
async def get_stats(
    short_code: str,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    result = await db.execute(select(URL).where(URL.short_code == short_code))
    url = result.scalar_one_or_none()

    if not url:
        raise HTTPException(status_code=404, detail="Short URL not found")
    if url.owner_id != current_user.id:
        raise HTTPException(status_code=403, detail="Not authorized to view these stats")

    return URLStats(
        short_code=url.short_code,
        original_url=url.original_url,
        click_count=url.click_count,
        created_at=url.created_at,
        owner=current_user.username
    )

@router.get("/my-urls", response_model=list[URLResponse])
async def get_my_urls(
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    result = await db.execute(select(URL).where(URL.owner_id == current_user.id))
    urls = result.scalars().all()
    return [
        URLResponse(
            short_code=u.short_code,
            original_url=u.original_url,
            short_url=f"{BASE_URL}/{u.short_code}",
            click_count=u.click_count,
            created_at=u.created_at
        ) for u in urls
    ]

@router.get("/{short_code}")
async def redirect_url(short_code: str, db: AsyncSession = Depends(get_db)):
    # Check Redis cache first
    cached = await get_cached_url(short_code)
    if cached:
        # Still update click count in DB
        result = await db.execute(select(URL).where(URL.short_code == short_code))
        url = result.scalar_one_or_none()
        if url:
            url.click_count += 1
            await db.commit()
        return RedirectResponse(url=cached, status_code=301)

    # Cache miss — hit database
    result = await db.execute(select(URL).where(URL.short_code == short_code))
    url = result.scalar_one_or_none()

    if not url:
        raise HTTPException(status_code=404, detail="Short URL not found")

    url.click_count += 1
    await db.commit()

    await set_cached_url(short_code, url.original_url)
    return RedirectResponse(url=url.original_url, status_code=301)
