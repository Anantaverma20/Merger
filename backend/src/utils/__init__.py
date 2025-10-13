from contextlib import asynccontextmanager
from fastapi import FastAPI
from loguru import logger
import time
from src.db.postgresql import postgres_db
from src.core.settings import get_settings
from src.db.models import rebuild_all_models

settings = get_settings()

# --- Lifespan Manager ---
@asynccontextmanager
async def lifespan(app: FastAPI):
    # --- SETUP PHASE ---
    logger.info(f"Starting up in {settings.ENVIRONMENT} mode...")
    start_time = time.time()
    
    # Resolve all model relationships before touching the database.
    rebuild_all_models()

    try:
        await postgres_db.create_db_and_tables()
        logger.success("Database connection verified. All data persists across restarts.")

    except Exception as e:
        logger.critical(f"Database connection failed: {e}")
        if settings.FAIL_FAST:
            raise RuntimeError("Database connection failed.") from e

    logger.info(f"Startup complete in {time.time() - start_time:.2f}s")
    
    # --- APPLICATION RUNNING ---
    yield
    
    # --- SHUTDOWN PHASE ---
    logger.info("Shutting down...")
