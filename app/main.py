from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from .routes import analyze, tts, patients, vitals
from .config import settings
import logging
from datetime import datetime, timezone

# Configure Logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

app = FastAPI(
    title=settings.APP_NAME,
    version=settings.APP_VERSION,
    description="Production-grade medical report analyzer using Google Vision and Gemini.",
    docs_url="/docs",
    openapi_url="/openapi.json"
)

# CORS
app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.CORS_ALLOW_ORIGINS,
    allow_origin_regex=r"^https://medinsightai(-[a-z0-9-]+)?\.vercel\.app$",
    allow_credentials=False,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Include Routers
app.include_router(analyze.router, tags=["Analysis"])
app.include_router(tts.router, tags=["TTS"])
app.include_router(patients.router, tags=["Patients"])
app.include_router(vitals.router, tags=["Vitals"])

from .services.db_service import get_supabase_client, DBService

@app.get("/api/db-keep-alive")
async def db_keep_alive():
    """
    Public keep-alive endpoint targeted by Vercel or Cron-Job.org.
    Triggers a database transaction to reset the 7-day pause timer.
    """
    try:
        # Initialize a basic client without an active user JWT token context
        supabase_client = get_supabase_client()
        
        # Run the tracking function via your DB Service
        result = DBService.execute_db_keep_alive(supabase_client)
        
        return {
            "status": "success",
            "message": "Database ping acknowledged",
            "db_response": result
        }
    except Exception as e:
        logger.error(f"Cron keep-alive routing error: {str(e)}")
        return {
            "status": "error",
            "detail": f"Failed to execute database lifecycle trigger: {str(e)}"
        }

@app.get("/health")
async def health():
    return {
        "status": "healthy", 
        "version": settings.APP_VERSION,
        "timestamp": datetime.now(timezone.utc).isoformat(),
        "features": ["analysis", "tts", "patients"]
    }

@app.get("/")
async def root():
    return {
        "message": f"Welcome to {settings.APP_NAME} API",
        "docs": "/docs"
    }

if __name__ == "__main__":
    import uvicorn
    uvicorn.run("app.main:app", host=settings.HOST, port=settings.PORT, reload=settings.DEBUG)
