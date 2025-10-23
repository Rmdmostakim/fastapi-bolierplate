# FastAPI Laravel-Style Boilerplate

A **FastAPI boilerplate** with Laravel-inspired features like:

* Config loader (`config()`)
* Logger (`log`)
* Storage (`Storage::disk()`)
* Rate limiting / throttle middleware
* Mail system (plain text & templates)
* CORS setup

---

## Folder Structure

```
root/
├── app/
│   ├── http/
│   │   ├── controllers/
│   │   ├── middleware/
│   │   │   ├── ratelimit.py
│   │   │   ├── throttle.py
│   │   │   └── cors.py
├── bootstrap/
│   ├── bootstrap.py
├── config/
│   ├── __init__.py
│   ├── app.py
│   ├── cache.py
│   ├── storage.py
│   ├── log.py
│   ├── database.py
│   ├── redis.py
│   └── mail.py
├── core/
│   ├── config_loader.py
│   ├── config.py
│   ├── logger.py
│   ├── storage.py
│   ├── mail.py
└── routes/
    └── api.py
```

---

## Installation

```bash
# Create virtual environment
python -m venv .venv
# Activate the virtual environment
# On Linux / Mac:
source .venv/bin/activate
# On Windows:
.venv\Scripts\activate

# Install all dependencies
pip install -r requirements.txt
```

---

## Configuration

Configure your `.env` file:

---

## Bootstrap App

```python
# main.py
from bootstrap.bootstrap import create_app

app = create_app()
```

---

## Config Helper

```python
from core.config import config

# Get values
app_name = config("app.name")
db_host = config("database.mysql.host", "localhost")
```

---

## Logger

```python
from core.logger import log

log.info("This is an info message")
log.warning("This is a warning")
log.error("This is an error")
```

---

## Storage

```python
from core.storage import Storage

# Default storage
Storage.store("example.txt", "Hello World")
content = Storage.get("example.txt")
Storage.delete("example.txt")

# Using disk
Storage.disk("local").store("image.png", file_bytes)
Storage.disk("s3").store("video.mp4", file_bytes)
```

### Media upload

```python
Storage.media("image.jpg").small().save()
Storage.media("image.jpg").tablet().save()
Storage.media("image.jpg").medium().save()
```

---

## Throttle Middleware (Per Route)

```python
from fastapi import APIRouter, Request
from app.http.middleware.throttle import ThrottleMiddleware

router = APIRouter()

@router.get("/ping")
@ThrottleMiddleware(limit=5, seconds=60)  # 5 requests per 60 seconds
async def ping(request: Request):
    return {"message": "pong"}
```

---

## RateLimit Middleware (Global)

```python
# bootstrap/bootstrap.py
from app.http.middleware.ratelimit import RateLimitMiddleware

app.add_middleware(RateLimitMiddleware, limit=100, seconds=60)  # 100 requests/min globally
```

---

## Mail

```python
from core.mail import Mail

# Plain text
Mail.to("user@example.com").subject("Hello").body("This is a message").send()

# Template email
Mail.to("user@example.com").subject("Welcome").template(
    "emails/welcome.html", {"name": "John"}
).send()

# With CC, BCC, attachment
Mail.to("user@example.com") \
    .cc("cc@example.com") \
    .bcc("bcc@example.com") \
    .subject("Report") \
    .body("Please find attached report") \
    .attach("./storage/report.pdf") \
    .send()
```

---

## CORS

```python
# bootstrap/bootstrap.py
from app.http.middleware.cors import setup_cors

setup_cors(app)  # Configured from .env
```

---

## Routes

```python
# routes/api.py
from fastapi import APIRouter

router = APIRouter()

@router.get("/hello")
async def hello():
    return {"message": "Hello World"}
```

Include in app:

```python
app.include_router(router, prefix="/api")
```

---
Cache System (Laravel-style)
from core.cache import Cache

# Basic cache
Cache.put("name", "John Doe", ttl=3600)
print(Cache.get("name"))
if Cache.has("name"):
    print("Key exists!")
Cache.forget("name")

# Laravel-style "remember" query cache
users = Cache.remember("users_all", ttl=3600, callback=lambda: get_all_users())

# Redis backend (if installed)
# .env -> CACHE_TYPE=redis
Cache.put("foo", "bar", ttl=120)
print(Cache.get("foo"))

# Simple TTL (default, no extra packages required)
Cache.put("token", "xyz123")
print(Cache.get("token"))

## Running the App

```bash
# Make sure your virtual environment is activated!
# Then run:
python -m venv .venv
python -m uvicorn main:app --reload
```