# ⚡ ViralGen AI — Multi-Modal Social Media Generator

> Generate 50+ campaign variations daily with AI-powered copy + images.  
> Stack: **Django 4.2 · Celery · Redis · Claude API · Stability AI SDXL**

---

## 🗂 Folder Structure

```
viralgen_ai/
├── manage.py
├── requirements.txt
├── .env.example                    # Copy to .env and fill in keys
├── db.sqlite3                      # Auto-created on first run
├── logs/
│   └── viralgen.log
├── media/
│   └── generated/                  # AI-generated images saved here
│
├── viralgen/                       # Django project config
│   ├── __init__.py                 # Registers Celery app
│   ├── settings.py                 # All config, reads from .env
│   ├── celery.py                   # Celery app + autodiscover
│   ├── urls.py                     # Root URL routing
│   └── wsgi.py
│
└── generator/                      # Main Django app
    ├── models.py                   # GenerationJob model (Week 4)
    ├── views.py                    # API + HTML views
    ├── urls.py                     # App URL patterns
    ├── tasks.py                    # Celery async tasks (Week 3)
    ├── agents.py                   # AI agents: enhancer, copy, image
    ├── personas.py                 # Brand voice personas + platforms
    ├── admin.py                    # Django admin config
    ├── apps.py
    ├── templates/
    │   └── generator/
    │       └── index.html          # Main SPA frontend
    └── static/
        └── generator/
            ├── css/viralgen.css    # Neon-industrial dark theme
            └── js/viralgen.js      # Polling, rendering, history
```

---

## 🚀 Quick Start

### 1. Clone & Install
```bash
git clone <repo> && cd viralgen_ai
python -m venv venv && source venv/bin/activate
pip install -r requirements.txt
```

### 2. Configure
```bash
cp .env.example .env
# Edit .env — add ANTHROPIC_API_KEY and STABILITY_API_KEY
```

### 3. Database Setup
```bash
python manage.py makemigrations generator
python manage.py migrate
python manage.py createsuperuser
```

### 4. Start Redis (required for Celery)
```bash
# macOS
brew install redis && redis-server

# Ubuntu/Debian
sudo apt install redis-server && sudo systemctl start redis

# Docker
docker run -d -p 6379:6379 redis:alpine
```

### 5. Start Celery Worker (separate terminal)
```bash
celery -A viralgen worker --loglevel=info --concurrency=4
```

### 6. Start Django Server
```bash
python manage.py runserver
```

Open http://localhost:8000 — ViralGen AI is live! 🎉

---

## 🔌 API Reference

| Method | Endpoint | Description |
|--------|----------|-------------|
| `POST` | `/api/jobs/submit/` | Submit generation job → returns `job_id` |
| `GET`  | `/api/jobs/<id>/status/` | Poll job status + results |
| `GET`  | `/api/jobs/history/` | Paginated job history |
| `GET`  | `/api/config/` | List personas & platforms |
| `GET`  | `/api/health/` | Health check |

### Submit Job
```json
POST /api/jobs/submit/
{
  "brief": "red running shoes for urban athletes",
  "platform": "instagram",
  "persona": "witty"
}
// Response 202:
{ "job_id": "uuid-...", "status": "pending" }
```

### Poll Status
```json
GET /api/jobs/<job_id>/status/
{
  "job_id": "...",
  "status": "completed",
  "enhanced_prompt": "photorealistic image of sleek red running shoes...",
  "copy": { "caption": "...", "hashtags": [...], "cta": "..." },
  "image_url": "/media/generated/<job_id>.png",
  "duration_seconds": 14.3
}
```

---

## 🏗 4-Week Implementation Plan

| Week | Goal | Key Deliverable |
|------|------|-----------------|
| 1 | Text Gen & Personas | `personas.py` + `CopyGeneratorAgent` |
| 2 | Image Pipeline | `PromptEnhancerAgent` + Stability AI integration |
| 3 | Async Queue | Celery worker + Redis + polling endpoint |
| 4 | Integration | Unified JSON, history logging, admin panel |

---

## 🎭 Brand Personas

| Persona | Use Case |
|---------|----------|
| 💼 Professional | B2B, corporate, SaaS |
| 😄 Witty | Consumer brands, viral content |
| ⚡ Urgent | Flash sales, CTAs, FOMO |
| ✨ Inspirational | Lifestyle, wellness, apparel |
| 👑 Luxury | Premium, high-end brands |

---

## 🐳 Production Deploy (Docker Compose)

```yaml
version: '3.8'
services:
  web:
    build: .
    command: gunicorn viralgen.wsgi:application --bind 0.0.0.0:8000
    env_file: .env
    depends_on: [redis]
    volumes: [./media:/app/media]

  worker:
    build: .
    command: celery -A viralgen worker --loglevel=info --concurrency=4
    env_file: .env
    depends_on: [redis]

  redis:
    image: redis:7-alpine
    volumes: [redis_data:/data]

volumes:
  redis_data:
```

---

## 📄 License
MIT
