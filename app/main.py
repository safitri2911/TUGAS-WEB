from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from app.core.config import settings

# ── Import semua controller (router) ─────────────────────────────────────────
from app.controllers.auth_controller import router as auth_router
from app.controllers.fakultas_controller import router as fakultas_router
# from app.controllers.prodi_controller import router as prodi_router   

# ── Inisialisasi App ──────────────────────────────────────────────────────────
app = FastAPI(
    title=settings.APP_NAME,
    version=settings.APP_VERSION,
    description="REST API Akademik dengan Layered Architecture",
    docs_url="/docs",
    redoc_url="/redoc",
)

# ── Middleware ────────────────────────────────────────────────────────────────
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],      
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# ── Daftarkan Router ──────────────────────────────────────────────────────────
app.include_router(auth_router,     prefix="/api/v1")
app.include_router(fakultas_router, prefix="/api/v1")
# app.include_router(prodi_router,  prefix="/api/v1")

# ── Health Check ──────────────────────────────────────────────────────────────
@app.get("/", tags=["Root"])
def root():
    return {
        "app": settings.APP_NAME,
        "version": settings.APP_VERSION,
        "status": "running",
        "docs": "/docs",
    }