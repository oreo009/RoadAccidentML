"""API routes for predictions and override governance."""

from fastapi import APIRouter, HTTPException, Depends, Header, status
from sqlalchemy.orm import Session
from typing import Optional, List
import pandas as pd
import numpy as np
from datetime import datetime
import logging
import os

from app.schemas import (
    PredictionRequest, PredictionResponse, BatchPredictionRequest,
    BatchPredictionResponse, LiveDataResponse, PredictionHistory,
    InsightResponse, ErrorResponse, OverrideRequest, OverrideDecisionResponse,
    OverrideStatusResponse, OverrideResetRequest, OverrideAdminResetRequest,
    PendingResetRequest
)
from app.services.prediction_service import PredictionService, DataAnalysisService
from app.models.database import (
    DatabaseManager,
    PredictionRecord,
    OverrideEvent,
    OverrideUserStatus,
)
from app.ml_model.model import AccidentRiskModel
from app.utils.cache import CacheManager
from app.security import verify_api_key

router = APIRouter(prefix="/api/v1", tags=["predictions"])

# Global instances (will be initialized in main.py)
db_manager: Optional[DatabaseManager] = None
model: Optional[AccidentRiskModel] = None
prediction_service: Optional[PredictionService] = None
cache: Optional[CacheManager] = None

logger = logging.getLogger(__name__)
ADMIN_RESET_TOKEN = os.getenv("ADMIN_RESET_TOKEN", "hackathon-admin-reset")
SUSPICIOUS_RISK_THRESHOLD = 70
WARNING_THRESHOLD = 2
BAN_THRESHOLD = 4
SHORT_WINDOW_LIMIT = 3


def get_db():
    """Dependency to get database session"""
    return db_manager.get_session()


def _get_or_create_override_status(db_session: Session, user_email: str, user_name: Optional[str] = None) -> OverrideUserStatus:
    record = db_session.query(OverrideUserStatus).filter(OverrideUserStatus.user_email == user_email).first()
    if record:
        if user_name and not record.user_name:
            record.user_name = user_name
        return record

    record = OverrideUserStatus(user_email=user_email, user_name=user_name)
    db_session.add(record)
    db_session.flush()
    return record


def _build_override_status_response(record: OverrideUserStatus, message: str) -> OverrideStatusResponse:
    return OverrideStatusResponse(
        user_email=record.user_email,
        user_name=record.user_name,
        status=record.status,
        total_override_count=record.total_override_count,
        suspicious_override_count=record.suspicious_override_count,
        warning_count=record.warning_count,
        reset_requested=record.reset_requested,
        last_override_at=record.last_override_at,
        requires_admin_reset=record.status == "banned",
        can_override=record.status != "banned",
        message=message,
    )


@router.post("/predict", response_model=PredictionResponse, status_code=200)
async def predict(
    request: PredictionRequest,
    x_api_key: str = Header(None),
    session: Session = Depends(get_db)
) -> PredictionResponse:
    """
    Predict accident risk based on current conditions
    
    **Parameters:**
    - traffic_density: 0-100
    - weather: clear | cloudy | rain | fog | snow
    - time_of_day: morning | afternoon | evening | night
    - road_type: highway | city | rural | urban
    - speed: 0-200 km/h
    """
    try:
        # Verify API key if provided
        if x_api_key:
            verify_api_key(x_api_key)
        
        # Check cache
        cache_key = cache._generate_key("predict", request.dict())
        cached_result = cache.get(cache_key)
        if cached_result:
            logger.info(f"Cache hit for prediction")
            return cached_result
        
        # Make prediction
        response = prediction_service.predict(request)
        
        # Save to database
        try:
            db_session = get_db()
            db_session.add(PredictionRecord(
                traffic_density=request.traffic_density,
                weather=request.weather,
                time_of_day=request.time_of_day,
                road_type=request.road_type,
                speed=request.speed,
                risk_score=response.risk_score,
                risk_level=response.risk_level,
                confidence=response.confidence,
                feature_importance=response.feature_importance,
                api_key_hash=hash(x_api_key) if x_api_key else None
            ))
            db_session.commit()
            db_session.close()
        except Exception as e:
            logger.error(f"Error saving prediction to database: {str(e)}")
        
        # Cache result
        cache.set(cache_key, response, ttl_seconds=300)
        
        return response
        
    except ValueError as ve:
        logger.error(f"Validation error: {str(ve)}")
        raise HTTPException(status_code=422, detail=str(ve))
    except Exception as e:
        logger.error(f"Prediction error: {str(e)}")
        raise HTTPException(status_code=500, detail="Internal server error")


@router.post("/predict/batch", response_model=BatchPredictionResponse, status_code=200)
async def predict_batch(
    batch_request: BatchPredictionRequest,
    x_api_key: str = Header(None),
    session: Session = Depends(get_db)
) -> BatchPredictionResponse:
    """
    Batch prediction for multiple conditions
    
    Supports up to 100 predictions per request
    """
    try:
        if x_api_key:
            verify_api_key(x_api_key)
        
        # Make predictions
        results = prediction_service.batch_predict(batch_request.predictions)
        
        # Save to database
        try:
            db_session = get_db()
            for original_req, result in zip(batch_request.predictions, results):
                db_session.add(PredictionRecord(
                    traffic_density=original_req.traffic_density,
                    weather=original_req.weather,
                    time_of_day=original_req.time_of_day,
                    road_type=original_req.road_type,
                    speed=original_req.speed,
                    risk_score=result.risk_score,
                    risk_level=result.risk_level,
                    confidence=result.confidence,
                    feature_importance=result.feature_importance,
                    api_key_hash=hash(x_api_key) if x_api_key else None
                ))
            db_session.commit()
            db_session.close()
        except Exception as e:
            logger.error(f"Error saving batch predictions: {str(e)}")
        
        # Calculate batch stats
        high_risk_count = sum(1 for r in results if r.risk_level == "High")
        avg_risk = np.mean([r.risk_score for r in results])
        
        return BatchPredictionResponse(
            results=results,
            total_predictions=len(results),
            high_risk_count=high_risk_count,
            average_risk_score=round(avg_risk, 2)
        )
        
    except Exception as e:
        logger.error(f"Batch prediction error: {str(e)}")
        raise HTTPException(status_code=500, detail="Batch prediction failed")


@router.get("/live-data", response_model=LiveDataResponse, status_code=200)
async def get_live_data() -> LiveDataResponse:
    """
    Get simulated live traffic data with predicted risk
    
    Simulates real-time traffic conditions
    """
    try:
        # Simulate live data
        np.random.seed(None)  # Use true randomness
        
        traffic_density = np.random.uniform(10, 80)
        weather = np.random.choice(['clear', 'cloudy', 'rain', 'fog', 'snow'])
        time_of_day = np.random.choice(['morning', 'afternoon', 'evening', 'night'])
        road_type = np.random.choice(['highway', 'city', 'rural', 'urban'])
        speed = np.random.uniform(30, 120)
        
        # Make prediction
        request = PredictionRequest(
            traffic_density=traffic_density,
            weather=weather,
            time_of_day=time_of_day,
            road_type=road_type,
            speed=speed
        )
        
        response = prediction_service.predict(request)
        
        return LiveDataResponse(
            traffic_density=round(traffic_density, 2),
            weather=weather,
            time_of_day=time_of_day,
            road_type=road_type,
            speed=round(speed, 2),
            predicted_risk_score=response.risk_score,
            timestamp=datetime.utcnow()
        )
        
    except Exception as e:
        logger.error(f"Live data error: {str(e)}")
        raise HTTPException(status_code=500, detail="Could not generate live data")


@router.get("/history", response_model=List[PredictionHistory], status_code=200)
async def get_history(
    limit: int = 50,
    x_api_key: str = Header(None),
    session: Session = Depends(get_db)
) -> List[PredictionHistory]:
    """
    Get prediction history
    
    Returns last N predictions (default: 50, max: 500)
    """
    try:
        if x_api_key:
            verify_api_key(x_api_key)
        
        limit = min(limit, 500)
        
        db_session = get_db()
        records = db_manager.get_predictions(db_session, limit)
        
        history = []
        for record in records:
            history.append(PredictionHistory(
                id=str(record.id),
                input_data={
                    'traffic_density': record.traffic_density,
                    'weather': record.weather,
                    'time_of_day': record.time_of_day,
                    'road_type': record.road_type,
                    'speed': record.speed
                },
                output_data={
                    'risk_score': record.risk_score,
                    'risk_level': record.risk_level,
                    'confidence': record.confidence,
                    'feature_importance': record.feature_importance
                },
                timestamp=record.timestamp
            ))
        
        return history
        
    except Exception as e:
        logger.error(f"History error: {str(e)}")
        raise HTTPException(status_code=500, detail="Could not retrieve history")


@router.get("/insights", response_model=InsightResponse, status_code=200)
async def get_insights(
    session: Session = Depends(get_db)
) -> InsightResponse:
    """
    Get insights and analysis from prediction history
    
    Includes trends, statistics, and recommendations
    """
    try:
        db_session = get_db()
        insights = DataAnalysisService.get_insights(db_session)
        return insights
    except Exception as e:
        logger.error(f"Insights error: {str(e)}")
        raise HTTPException(status_code=500, detail="Could not generate insights")


@router.get("/trends", status_code=200)
async def get_trends(
    hours: int = 24,
    session: Session = Depends(get_db)
):
    """
    Get risk trends over time
    
    Returns average risk score per hour
    """
    try:
        db_session = get_db()
        trends = DataAnalysisService.get_risk_trend(db_session, hours)
        return trends
    except Exception as e:
        logger.error(f"Trends error: {str(e)}")
        raise HTTPException(status_code=500, detail="Could not calculate trends")


@router.get("/weather-impact", status_code=200)
async def get_weather_impact(
    session: Session = Depends(get_db)
):
    """
    Analyze how weather conditions impact accident risk
    """
    try:
        db_session = get_db()
        impact = DataAnalysisService.get_weather_impact(db_session)
        return impact
    except Exception as e:
        logger.error(f"Weather impact error: {str(e)}")
        raise HTTPException(status_code=500, detail="Could not analyze weather impact")


@router.get("/override/status", response_model=OverrideStatusResponse, status_code=200)
async def get_override_status(
    user_email: str,
    user_name: Optional[str] = None,
    session: Session = Depends(get_db),
) -> OverrideStatusResponse:
    """Get the current override standing for a user."""
    try:
        db_session = get_db()
        status_record = _get_or_create_override_status(db_session, user_email, user_name)
        db_session.commit()
        response = _build_override_status_response(
            status_record,
            "Override access is available." if status_record.status != "banned" else "Override access is currently banned pending admin reset.",
        )
        db_session.close()
        return response
    except Exception as e:
        logger.error(f"Override status error: {str(e)}")
        raise HTTPException(status_code=500, detail="Could not retrieve override status")


@router.post("/override/request", response_model=OverrideDecisionResponse, status_code=200)
async def request_override(
    request: OverrideRequest,
    session: Session = Depends(get_db),
) -> OverrideDecisionResponse:
    """Attempt an emergency override and apply warning/ban logic."""
    try:
        db_session = get_db()
        status_record = _get_or_create_override_status(db_session, request.user_email, request.user_name)

        if status_record.status == "banned":
            event = OverrideEvent(
                user_email=request.user_email,
                user_name=request.user_name,
                emergency_reason=request.emergency_reason,
                risk_score=request.risk_score,
                risk_level=request.risk_level,
                password_verified=request.password_verified,
                suspicious=True,
                approved=False,
                status_after_event=status_record.status,
                message="Override denied because the account is banned pending admin review.",
            )
            db_session.add(event)
            db_session.commit()
            response = _build_override_status_response(
                status_record,
                "Override is blocked. Submit a reset request for admin review.",
            )
            db_session.close()
            return OverrideDecisionResponse(**response.model_dump(), approved=False, suspicious=True)

        recent_override_count = db_session.query(OverrideEvent).filter(
            OverrideEvent.user_email == request.user_email
        ).count()
        suspicious = (
            request.risk_score < SUSPICIOUS_RISK_THRESHOLD
            or recent_override_count >= SHORT_WINDOW_LIMIT
            or not request.password_verified
        )

        status_record.total_override_count += 1
        status_record.last_override_at = datetime.utcnow()
        status_record.user_name = request.user_name or status_record.user_name

        approved = request.password_verified
        message = "Emergency override approved."

        if suspicious:
            status_record.suspicious_override_count += 1
            status_record.warning_count = max(status_record.warning_count, 1)
            message = "Override approved, but this action was flagged as suspicious and logged."

            if status_record.suspicious_override_count >= BAN_THRESHOLD:
                status_record.status = "banned"
                approved = False
                status_record.warning_count = BAN_THRESHOLD
                message = "Override denied. Repeated misuse triggered a ban. Admin reset is now required."
            elif status_record.suspicious_override_count >= WARNING_THRESHOLD:
                status_record.status = "warned"
                status_record.warning_count = status_record.suspicious_override_count
                message = "Override approved with warning. Repeated suspicious use will lead to a ban."
        else:
            if status_record.status != "banned":
                status_record.status = "active"

        event = OverrideEvent(
            user_email=request.user_email,
            user_name=request.user_name,
            emergency_reason=request.emergency_reason,
            risk_score=request.risk_score,
            risk_level=request.risk_level,
            password_verified=request.password_verified,
            suspicious=suspicious,
            approved=approved,
            status_after_event=status_record.status,
            message=message,
        )
        db_session.add(event)
        db_session.commit()
        db_session.refresh(status_record)

        response = _build_override_status_response(status_record, message)
        db_session.close()
        return OverrideDecisionResponse(
            **response.model_dump(),
            approved=approved,
            suspicious=suspicious,
        )
    except Exception as e:
        logger.error(f"Override request error: {str(e)}")
        raise HTTPException(status_code=500, detail="Could not process override request")


@router.post("/override/request-reset", response_model=OverrideStatusResponse, status_code=200)
async def request_override_reset(
    request: OverrideResetRequest,
    session: Session = Depends(get_db),
) -> OverrideStatusResponse:
    """Allow a banned user to request admin review."""
    try:
        db_session = get_db()
        status_record = _get_or_create_override_status(db_session, request.user_email)
        status_record.reset_requested = True
        status_record.reset_request_reason = request.reason
        db_session.commit()
        response = _build_override_status_response(
            status_record,
            "Reset request submitted. An admin must review the account before override access is restored.",
        )
        db_session.close()
        return response
    except Exception as e:
        logger.error(f"Override reset request error: {str(e)}")
        raise HTTPException(status_code=500, detail="Could not submit reset request")


@router.post("/override/admin/reset", response_model=OverrideStatusResponse, status_code=200)
async def admin_reset_override_status(
    request: OverrideAdminResetRequest,
    x_admin_token: str = Header(None),
    session: Session = Depends(get_db),
) -> OverrideStatusResponse:
    """Admin action to restore override access after a ban."""
    if x_admin_token != ADMIN_RESET_TOKEN:
        raise HTTPException(status_code=401, detail="Invalid admin token")

    try:
        db_session = get_db()
        status_record = _get_or_create_override_status(db_session, request.user_email)
        status_record.status = "active"
        status_record.warning_count = 0
        status_record.suspicious_override_count = 0
        status_record.reset_requested = False
        status_record.reset_request_reason = request.admin_note
        db_session.commit()
        response = _build_override_status_response(
            status_record,
            "Override access restored by admin.",
        )
        db_session.close()
        return response
    except Exception as e:
        logger.error(f"Admin override reset error: {str(e)}")
        raise HTTPException(status_code=500, detail="Could not reset override status")


@router.get("/override/admin/pending-resets", response_model=List[PendingResetRequest], status_code=200)
async def get_pending_reset_requests(
    x_admin_token: str = Header(None),
    session: Session = Depends(get_db),
) -> List[PendingResetRequest]:
    """Get list of users who have requested override access reset."""
    if x_admin_token != ADMIN_RESET_TOKEN:
        raise HTTPException(status_code=401, detail="Invalid admin token")

    try:
        db_session = get_db()
        pending_records = db_session.query(OverrideUserStatus).filter(
            OverrideUserStatus.reset_requested == True
        ).all()
        
        pending_requests = []
        for record in pending_records:
            pending_requests.append(PendingResetRequest(
                user_email=record.user_email,
                user_name=record.user_name,
                reset_request_reason=record.reset_request_reason,
                last_override_at=record.last_override_at
            ))
        
        db_session.close()
        return pending_requests
    except Exception as e:
        logger.error(f"Get pending resets error: {str(e)}")
        raise HTTPException(status_code=500, detail="Could not retrieve pending resets")
