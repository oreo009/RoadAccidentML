"""
Health and system status routes
"""

from fastapi import APIRouter, HTTPException
from datetime import datetime
import logging

from app.schemas import HealthResponse
from app.models.database import DatabaseManager
from app.ml_model.model import AccidentRiskModel

router = APIRouter(prefix="/api/v1", tags=["system"])

logger = logging.getLogger(__name__)

# Global instances
db_manager: DatabaseManager = None
model: AccidentRiskModel = None


@router.get("/health", response_model=HealthResponse, status_code=200)
async def health_check() -> HealthResponse:
    """
    Check system health and status
    
    Returns:
    - status: OK or ERROR
    - model_loaded: Whether ML model is loaded
    - database_connected: Whether database is connected
    """
    try:
        # Check model
        model_loaded = model is not None and model.model is not None
        
        # Check database
        db_connected = False
        try:
            session = db_manager.get_session()
            session.execute("SELECT 1")
            session.close()
            db_connected = True
        except Exception as e:
            logger.error(f"Database connection check failed: {str(e)}")
        
        status = "OK" if model_loaded and db_connected else "PARTIAL"
        
        return HealthResponse(
            status=status,
            timestamp=datetime.utcnow(),
            model_loaded=model_loaded,
            database_connected=db_connected,
            version="1.0.0"
        )
        
    except Exception as e:
        logger.error(f"Health check error: {str(e)}")
        raise HTTPException(status_code=500, detail="Health check failed")


@router.get("/status")
async def status():
    """Get detailed system status"""
    try:
        return {
            "service": "Accident Risk Prediction API",
            "version": "1.0.0",
            "status": "running",
            "timestamp": datetime.utcnow().isoformat(),
            "model": {
                "loaded": model is not None and model.model is not None,
                "version": model.version if model else "unknown",
                "type": "RandomForest" if model and hasattr(model.model, 'n_estimators') else "unknown"
            },
            "database": {
                "type": "SQLite"
            }
        }
    except Exception as e:
        logger.error(f"Status error: {str(e)}")
        raise HTTPException(status_code=500, detail="Could not get status")


@router.get("/stats")
async def get_stats():
    """Get system statistics"""
    try:
        session = db_manager.get_session()
        stats = db_manager.get_prediction_stats(session)
        return stats
    except Exception as e:
        logger.error(f"Stats error: {str(e)}")
        raise HTTPException(status_code=500, detail="Could not get statistics")
