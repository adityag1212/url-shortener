import pytest
from httpx import AsyncClient, ASGITransport
from app.main import app

@pytest.mark.asyncio
async def test_register_user():
    async with AsyncClient(transport=ASGITransport(app=app), base_url="http://test") as ac:
        response = await ac.post("/auth/register", json={
            "email": "newuser@example.com",
            "username": "newuser",
            "password": "password123"
        })
    assert response.status_code == 201
    assert response.json()["username"] == "newuser"

@pytest.mark.asyncio
async def test_register_duplicate_user():
    async with AsyncClient(transport=ASGITransport(app=app), base_url="http://test") as ac:
        await ac.post("/auth/register", json={
            "email": "dupe@example.com",
            "username": "dupeuser",
            "password": "password123"
        })
        response = await ac.post("/auth/register", json={
            "email": "dupe@example.com",
            "username": "dupeuser",
            "password": "password123"
        })
    assert response.status_code == 400

@pytest.mark.asyncio
async def test_login_success():
    async with AsyncClient(transport=ASGITransport(app=app), base_url="http://test") as ac:
        await ac.post("/auth/register", json={
            "email": "login@example.com",
            "username": "loginuser",
            "password": "password123"
        })
        response = await ac.post("/auth/login", data={
            "username": "loginuser",
            "password": "password123"
        })
    assert response.status_code == 200
    assert "access_token" in response.json()

@pytest.mark.asyncio
async def test_login_wrong_password():
    async with AsyncClient(transport=ASGITransport(app=app), base_url="http://test") as ac:
        response = await ac.post("/auth/login", data={
            "username": "loginuser",
            "password": "wrongpassword"
        })
    assert response.status_code == 401
