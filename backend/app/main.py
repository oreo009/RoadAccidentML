"""
Main FastAPI application
"""

from fastapi import FastAPI, Request
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse
from contextlib import asynccontextmanager
import logging
from datetime import datetime
import uuid

from app.utils.logging_config import setup_logging
from app.ml_model.model import AccidentRiskModel
from app.models.database import DatabaseManager
from app.services.prediction_service import PredictionService
from app.utils.cache import CacheManager
from app.routes import predictions, health
from app.security import VALID_API_KEYS

# Setup logging
logger = setup_logging()

# Global instances
db_manager = None
model = None
prediction_service = None
cache = None


@asynccontextmanager
async def lifespan(app: FastAPI):
    """Application startup and shutdown"""
    global db_manager, model, prediction_service, cache
    
    try:
        logger.info("Starting application...")
        
        # Initialize database
        db_manager = DatabaseManager()
        db_manager.init_db()
        logger.info("Database initialized")
        
        # Load/train ML model
        model = AccidentRiskModel("models/risk_model.joblib")
        model.load()
        logger.info(f"ML Model loaded - Version: {model.version}")
        
        # Initialize services
        prediction_service = PredictionService(model)
        logger.info("Prediction service initialized")
        
        # Initialize cache
        cache = CacheManager(ttl_seconds=300)
        logger.info("Cache initialized")
        
        # Inject global instances into routes
        predictions.db_manager = db_manager
        predictions.model = model
        predictions.prediction_service = prediction_service
        predictions.cache = cache
        
        health.db_manager = db_manager
        health.model = model
        
        logger.info("Application started successfully")
        
        yield
        
        logger.info("Shutting down application...")
        
    except Exception as e:
        logger.error(f"Failed to start application: {str(e)}")
        raise


# Create FastAPI app
app = FastAPI(
    title="Accident Risk Prediction API",
    description="AI-powered system for predicting accident risk based on traffic conditions",
    version="1.0.0",
    docs_url="/api/docs",
    redoc_url="/api/redoc",
    openapi_url="/api/openapi.json",
    lifespan=lifespan
)

# Add CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


# Middleware for request logging and ID
@app.middleware("http")
async def add_request_id(request: Request, call_next):
    """Add request ID and log requests"""
    request_id = str(uuid.uuid4())
    request.state.request_id = request_id
    
    logger.info(f"[{request_id}] {request.method} {request.url.path}")
    
    response = await call_next(request)
    response.headers["X-Request-ID"] = request_id
    return response


# Exception handlers
@app.exception_handler(ValueError)
async def value_error_handler(request: Request, exc: ValueError):
    """Handle validation errors"""
    request_id = getattr(request.state, "request_id", "unknown")
    logger.error(f"[{request_id}] Validation error: {str(exc)}")
    
    return JSONResponse(
        status_code=422,
        content={
            "error": "Validation Error",
            "detail": str(exc),
            "timestamp": datetime.utcnow().isoformat(),
            "request_id": request_id
        }
    )


@app.exception_handler(Exception)
async def general_exception_handler(request: Request, exc: Exception):
    """Handle general exceptions"""
    request_id = getattr(request.state, "request_id", "unknown")
    logger.error(f"[{request_id}] Unexpected error: {str(exc)}")
    
    return JSONResponse(
        status_code=500,
        content={
            "error": "Internal Server Error",
            "detail": "An unexpected error occurred",
            "timestamp": datetime.utcnow().isoformat(),
            "request_id": request_id
        }
    )


# Root endpoint
@app.get("/", tags=["root"])
async def root():
    """API root endpoint"""
    return {
        "service": "Accident Risk Prediction API",
        "version": "1.0.0",
        "docs": "/api/docs",
        "health": "/api/v1/health",
        "api": {
            "predict": "POST /api/v1/predict",
            "batch_predict": "POST /api/v1/predict/batch",
            "live_data": "GET /api/v1/live-data",
            "history": "GET /api/v1/history",
            "insights": "GET /api/v1/insights",
            "trends": "GET /api/v1/trends",
            "weather_impact": "GET /api/v1/weather-impact"
        }
    }


# Include routers
app.include_router(predictions.router)
app.include_router(health.router)


# Test endpoint
@app.get("/api/test", tags=["test"])
async def test():
    """Test endpoint"""
    logger.info("Test endpoint called")
    return {
        "message": "API is working correctly",
        "timestamp": datetime.utcnow().isoformat(),
        "valid_api_keys_count": len(VALID_API_KEYS)
    }


if __name__ == "__main__":
    import uvicorn
    
    uvicorn.run(
        "app.main:app",
        host="0.0.0.0",
        port=5000,
        reload=True,
        log_level="info"
    )
