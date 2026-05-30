# URL Shortener API

A production-grade URL shortener built with FastAPI, SQLite, and Redis (Upstash).

## Features
- JWT-based authentication (register/login)
- Shorten any URL with auto-generated or custom short codes
- Redis caching for fast redirects
- Click tracking and per-URL stats
- Rate limiting (10 requests/minute per IP)
- Fully tested with pytest

## Tech Stack
- **Backend:** FastAPI, Python 3.14
- **Database:** SQLite via SQLAlchemy (async)
- **Cache:** Redis via Upstash
- **Auth:** JWT (python-jose) + bcrypt (passlib)
- **Deployment:** Render

## API Endpoints

| Method | Endpoint | Auth | Description |
|--------|----------|------|-------------|
| POST | /auth/register | No | Register a new user |
| POST | /auth/login | No | Login and get JWT token |
| POST | /shorten | Yes | Shorten a URL |
| GET | /{short_code} | No | Redirect to original URL |
| GET | /stats/{short_code} | Yes | Get URL click stats |
| GET | /my-urls | Yes | List all your URLs |

## Local Setup

```bash
git clone https://github.com/yourusername/url-shortener
cd url-shortener
python -m venv venv
source venv/Scripts/activate  # Windows
pip install -r requirements.txt
cp .env.example .env           # Fill in your values
uvicorn app.main:app --reload
```

Visit `http://localhost:8000/docs` for interactive API docs.

## Running Tests

```bash
pytest tests/ -v
```

## Environment Variables

See `.env.example` for required variables.
