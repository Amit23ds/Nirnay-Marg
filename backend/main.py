from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles
import os
from dotenv import load_dotenv

from database.connection import init_db, close_db
from api import upload, extraction, action_plan, verification, dashboard

load_dotenv()

app = FastAPI(
    title="NirnayMarg API",
    description="Court Judgment to Action Plan Converter",
    version="1.0.0"
)

# CORS middleware
origins = os.getenv("ALLOWED_ORIGINS", "http://localhost:3000").split(",")
app.add_middleware(
    CORSMiddleware,
    allow_origins=origins,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Include routers
app.include_router(upload.router)
app.include_router(extraction.router)
app.include_router(action_plan.router)
app.include_router(verification.router)
app.include_router(dashboard.router)

# Static file serving for PDFs
UPLOAD_DIR = os.getenv("UPLOAD_DIR", "./uploads")
os.makedirs(UPLOAD_DIR, exist_ok=True)

try:
    app.mount("/uploads", StaticFiles(directory=UPLOAD_DIR), name="uploads")
except Exception as e:
    print(f"Warning: Could not mount uploads directory: {e}")


@app.on_event("startup")
async def startup():
    """Initialize database on startup"""
    await init_db()
    print("Database initialized")


@app.on_event("shutdown")
async def shutdown():
    """Close database connections on shutdown"""
    await close_db()
    print("Database closed")


@app.get("/health")
async def health_check():
    """Health check endpoint"""
    return {
        "status": "healthy",
        "service": "NirnayMarg API",
        "version": "1.0.0"
    }


@app.get("/")
async def root():
    """Root endpoint"""
    return {
        "message": "NirnayMarg - Court Judgment to Action Plan Converter",
        "endpoints": {
            "upload": "/api/upload/judgment (POST)",
            "status": "/api/upload/status/{case_record_id} (GET)",
            "extraction": "/api/extraction/{case_record_id} (GET)",
            "verification": "/api/verification/{case_record_id} (GET)",
            "dashboard": "/api/dashboard/stats (GET)",
            "docs": "/docs"
        }
    }


if __name__ == "__main__":
    import uvicorn
    uvicorn.run(
        "main:app",
        host="0.0.0.0",
        port=8000,
        reload=True
    )
