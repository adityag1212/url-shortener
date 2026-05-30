import pytest
from httpx import AsyncClient, ASGITransport
from app.main import app

async def get_token(ac: AsyncClient, suffix: str = "") -> str:
    await ac.post("/auth/register", json={
        "email": f"urltest{suffix}@example.com",
        "username": f"urltest{suffix}",
        "password": "password123"
    })
    response = await ac.post("/auth/login", data={
        "username": f"urltest{suffix}",
        "password": "password123"
    })
    return response.json()["access_token"]

@pytest.mark.asyncio
async def test_shorten_url():
    async with AsyncClient(transport=ASGITransport(app=app), base_url="http://test") as ac:
        token = await get_token(ac, "1")
        response = await ac.post("/shorten",
            json={"original_url": "https://www.github.com"},
            headers={"Authorization": f"Bearer {token}"}
        )
    assert response.status_code == 201
    assert "short_code" in response.json()

@pytest.mark.asyncio
async def test_redirect_url():
    async with AsyncClient(transport=ASGITransport(app=app), base_url="http://test") as ac:
        token = await get_token(ac, "2")
        shorten = await ac.post("/shorten",
            json={"original_url": "https://www.github.com"},
            headers={"Authorization": f"Bearer {token}"}
        )
        code = shorten.json()["short_code"]
        response = await ac.get(f"/{code}", follow_redirects=False)
    assert response.status_code == 301

@pytest.mark.asyncio
async def test_url_stats():
    async with AsyncClient(transport=ASGITransport(app=app), base_url="http://test") as ac:
        token = await get_token(ac, "3")
        shorten = await ac.post("/shorten",
            json={"original_url": "https://www.github.com"},
            headers={"Authorization": f"Bearer {token}"}
        )
        code = shorten.json()["short_code"]
        response = await ac.get(f"/stats/{code}",
            headers={"Authorization": f"Bearer {token}"}
        )
    assert response.status_code == 200
    assert response.json()["short_code"] == code

@pytest.mark.asyncio
async def test_my_urls():
    async with AsyncClient(transport=ASGITransport(app=app), base_url="http://test") as ac:
        token = await get_token(ac, "4")
        await ac.post("/shorten",
            json={"original_url": "https://www.github.com"},
            headers={"Authorization": f"Bearer {token}"}
        )
        response = await ac.get("/my-urls",
            headers={"Authorization": f"Bearer {token}"}
        )
    assert response.status_code == 200
    assert len(response.json()) >= 1
