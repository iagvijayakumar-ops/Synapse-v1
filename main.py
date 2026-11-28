"""
SYNAPSE API - AI-Powered Adaptive Learning Platform

Production entry point running FastAPI and Uvicorn.
"""

import os
import sys
import logging
from contextlib import asynccontextmanager
import uvicorn
from fastapi import FastAPI, Request
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse

from config import ALLOWED_ORIGINS, GROQ_API_KEY, PORT, ENVIRONMENT
from routers import tree_router, node_router, session_router

# Setup logging
logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s [%(levelname)s] %(name)s: %(message)s",
    handlers=[logging.StreamHandler(sys.stdout)]
)
logger = logging.getLogger("synapse.main")

@asynccontextmanager
async def lifespan(app: FastAPI):
    # Startup logic
    logger.info("Starting Synapse API backend...")
    logger.info(f"Environment: {ENVIRONMENT}")
    logger.info(f"CORS allowed origins: {ALLOWED_ORIGINS}")
    if not GROQ_API_KEY:
        logger.warning("WARNING: GROQ_API_KEY is not set! Set it in your environment to enable AI features.")
    yield
    # Shutdown logic
    logger.info("Shutting down Synapse API backend...")

app = FastAPI(
    title="Synapse API",
    description="Adaptive Learning Platform Backend",
    version="1.0.0",
    lifespan=lifespan
)

# CORS configuration
app.add_middleware(
    CORSMiddleware,
    allow_origins=ALLOWED_ORIGINS,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Global unhandled exception handler to return clean JSON error responses
@app.exception_handler(Exception)
async def global_exception_handler(request: Request, exc: Exception):
    logger.error(f"Unhandled server error on {request.method} {request.url.path}: {exc}", exc_info=True)
    return JSONResponse(
        status_code=500,
        content={
            "detail": "An internal server error occurred.",
            "error_type": exc.__class__.__name__
        }
    )

# Include Routers
app.include_router(tree_router.router)
app.include_router(node_router.router)
app.include_router(session_router.router)

# Root endpoint
@app.get("/", tags=["Health Check"])
async def root():
    return {
        "status": "ok",
        "service": "Synapse API",
        "version": "1.0.0"
    }

# Explicit /health endpoint required for Render and production monitoring
@app.get("/health", tags=["Health Check"])
async def health():
    return {
        "status": "healthy",
        "service": "Synapse API",
        "groq_configured": bool(GROQ_API_KEY),
        "environment": ENVIRONMENT
    }

if __name__ == "__main__":
    server_port = int(os.getenv("PORT", PORT))
    is_reload = ENVIRONMENT == "development"
    uvicorn.run("main:app", host="0.0.0.0", port=server_port, reload=is_reload)
