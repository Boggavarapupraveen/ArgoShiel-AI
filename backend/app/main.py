import time
from collections import defaultdict
from contextlib import asynccontextmanager
from fastapi import FastAPI, Request
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse
from fastapi.staticfiles import StaticFiles
from .api.v1 import agent, analytics, auth, detections, devices, expert, management, pests, reports
from .core.config import settings
from .core.database import Base, SessionLocal, engine
from .core.seed import seed_database


@asynccontextmanager
async def lifespan(app: FastAPI):
    Base.metadata.create_all(bind=engine)
    db = SessionLocal()
    try:
        seed_database(db)
    finally:
        db.close()
    yield


app = FastAPI(
    title=settings.APP_NAME,
    description="Unknown-Aware Crop Pest Detection on Edge Devices Using Lightweight Deep Learning",
    version="1.0.0",
    lifespan=lifespan,
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.cors_origins_list,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Simple in-memory rate limiter per IP
_rate_buckets: dict[str, list[float]] = defaultdict(list)


@app.middleware("http")
async def rate_limit_middleware(request: Request, call_next):
    if request.url.path.startswith("/api/"):
        ip = request.client.host if request.client else "unknown"
        now = time.time()
        window = [t for t in _rate_buckets[ip] if now - t < 60.0]
        if len(window) >= settings.RATE_LIMIT_PER_MINUTE * 4:
            return JSONResponse(status_code=429, content={"detail": "Rate limit exceeded. Please try again shortly."})
        window.append(now)
        _rate_buckets[ip] = window
    return await call_next(request)


# Ensure upload directory exists before mounting StaticFiles
settings.upload_path.mkdir(parents=True, exist_ok=True)
app.mount("/storage/uploads", StaticFiles(directory=str(settings.upload_path)), name="uploads")

prefix = settings.API_V1_PREFIX
app.include_router(auth.router, prefix=prefix)
app.include_router(detections.router, prefix=prefix)
app.include_router(pests.router, prefix=prefix)
app.include_router(management.router, prefix=prefix)
app.include_router(expert.router, prefix=prefix)
app.include_router(devices.router, prefix=prefix)
app.include_router(analytics.router, prefix=prefix)
app.include_router(reports.router, prefix=prefix)
app.include_router(agent.router, prefix=prefix)


@app.get("/health")
def health_check():
    return {"status": "healthy", "app": settings.APP_NAME}
