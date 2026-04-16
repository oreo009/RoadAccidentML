"""
Pydantic models for request/response validation
"""

from pydantic import BaseModel, Field, validator
from typing import Optional, List
from datetime import datetime


class PredictionRequest(BaseModel):
    """Request model for accident risk prediction with optional advanced features"""
    # Base features
    traffic_density: float = Field(..., ge=0, le=100, description="Traffic density 0-100")
    weather: str = Field(..., description="Weather condition")
    time_of_day: str = Field(..., description="Time of day")
    road_type: str = Field(..., description="Type of road")
    speed: float = Field(..., ge=0, le=200, description="Vehicle speed in km/h")
    
    # Optional advanced features for enhanced analysis
    driver_experience: Optional[str] = Field("intermediate", description="Driver experience: novice, intermediate, expert")
    vehicle_type: Optional[str] = Field("sedan", description="Vehicle type: sedan, suv, truck, sports")
    visibility_distance: Optional[float] = Field(500, ge=10, le=1000, description="Visibility distance in meters")
    driver_alertness: Optional[float] = Field(85, ge=0, le=100, description="Driver alertness score 0-100")
    location_zone_risk: Optional[str] = Field("low", description="Location zone risk: low, medium, high")
    road_condition: Optional[str] = Field("dry", description="Road condition: dry, wet, icy, gravel")
    traffic_flow: Optional[float] = Field(None, description="Traffic flow rate 0-100")
    speed_variance: Optional[float] = Field(5, ge=0, le=50, description="Speed variance/consistency indicator")

    @validator('weather')
    def validate_weather(cls, v):
        allowed = {'clear', 'cloudy', 'rain', 'fog', 'snow'}
        if v.lower() not in allowed:
            raise ValueError(f'Weather must be one of {allowed}')
        return v.lower()

    @validator('time_of_day')
    def validate_time(cls, v):
        allowed = {'morning', 'afternoon', 'evening', 'night'}
        if v.lower() not in allowed:
            raise ValueError(f'Time of day must be one of {allowed}')
        return v.lower()

    @validator('road_type')
    def validate_road(cls, v):
        allowed = {'highway', 'city', 'rural', 'urban'}
        if v.lower() not in allowed:
            raise ValueError(f'Road type must be one of {allowed}')
        return v.lower()
    
    @validator('driver_experience')
    def validate_experience(cls, v):
        if v:
            allowed = {'novice', 'intermediate', 'expert'}
            if v.lower() not in allowed:
                raise ValueError(f'Driver experience must be one of {allowed}')
            return v.lower()
        return v
    
    @validator('vehicle_type')
    def validate_vehicle(cls, v):
        if v:
            allowed = {'sedan', 'suv', 'truck', 'sports'}
            if v.lower() not in allowed:
                raise ValueError(f'Vehicle type must be one of {allowed}')
            return v.lower()
        return v
    
    @validator('location_zone_risk')
    def validate_zone(cls, v):
        if v:
            allowed = {'low', 'medium', 'high'}
            if v.lower() not in allowed:
                raise ValueError(f'Location zone risk must be one of {allowed}')
            return v.lower()
        return v
    
    @validator('road_condition')
    def validate_condition(cls, v):
        if v:
            allowed = {'dry', 'wet', 'icy', 'gravel'}
            if v.lower() not in allowed:
                raise ValueError(f'Road condition must be one of {allowed}')
            return v.lower()
        return v

    model_config = {
        "json_schema_extra": {
            "example": {
                "traffic_density": 45.5,
                "weather": "rain",
                "time_of_day": "afternoon",
                "road_type": "highway",
                "speed": 80.0,
                "driver_experience": "intermediate",
                "vehicle_type": "sedan",
                "visibility_distance": 400,
                "driver_alertness": 85,
                "location_zone_risk": "low",
                "road_condition": "wet",
                "traffic_flow": 35,
                "speed_variance": 5
            }
        }
    }


class PredictionResponse(BaseModel):
    """Response model for accident risk prediction with advanced analysis"""
    risk_score: float = Field(..., ge=0, le=100, description="Risk score 0-100")
    risk_level: str = Field(..., description="Risk level: Low, Medium, or High")
    confidence: float = Field(..., ge=0, le=100, description="Model confidence percentage")
    recommendations: List[str] = Field(..., description="Safety recommendations and alerts")
    feature_importance: dict = Field(..., description="Feature importance scores")
    timestamp: datetime = Field(default_factory=datetime.utcnow)
    model_version: str = Field(..., description="ML model version used")
    
    # Advanced analysis fields
    anomaly_detection: Optional[dict] = Field(None, description="Anomaly detection results")
    contextual_risk_assessment: Optional[dict] = Field(None, description="Contextual risk assessment")
    accident_probability: Optional[dict] = Field(None, description="Estimated accident probability")
    risk_trend: Optional[dict] = Field(None, description="Risk trend analysis")
    
    model_config = {
        "protected_namespaces": (),
        "json_schema_extra": {
            "example": {
                "risk_score": 65.5,
                "risk_level": "Medium",
                "confidence": 92.3,
                "recommendations": [
                    "⚠️ MEDIUM RISK: 65.5/100 - Stay alert",
                    "🚗 Moderate traffic: Increase following distance to 3 seconds",
                    "🌧️ Rain detected: Activate wipers, brake earlier"
                ],
                "feature_importance": {
                    "traffic_density": 0.35,
                    "speed": 0.25,
                    "weather": 0.20,
                    "driver_alertness": 0.12,
                    "time_of_day": 0.08
                },
                "timestamp": "2024-04-06T10:30:00",
                "model_version": "v2.1.0",
                "anomaly_detection": {
                    "has_anomalies": False,
                    "anomalies": [],
                    "anomaly_types": [],
                    "severity": "normal"
                },
                "contextual_risk_assessment": {
                    "base_risk_level": "medium",
                    "contextual_risk_level": "medium",
                    "context_factors": [],
                    "needs_extra_caution": False
                },
                "accident_probability": {
                    "estimated_probability": 12.5,
                    "probability_range_low": 8.2,
                    "probability_range_high": 17.3,
                    "confidence_level": 75.0,
                    "interpretation": "Moderate probability"
                },
                "risk_trend": {
                    "trend": "calculated",
                    "average_risk": 58.3,
                    "trend_direction": "decreasing",
                    "volatility": "low",
                    "current_vs_average": 7.2
                }
            }
        }
    }


class BatchPredictionRequest(BaseModel):
    """Request model for batch predictions"""
    predictions: List[PredictionRequest] = Field(..., max_items=100)

    model_config = {
        "json_schema_extra": {
            "example": {
                "predictions": [
                    {
                        "traffic_density": 45.5,
                        "weather": "rain",
                        "time_of_day": "afternoon",
                        "road_type": "highway",
                        "speed": 80.0
                    },
                    {
                        "traffic_density": 20.0,
                        "weather": "clear",
                        "time_of_day": "morning",
                        "road_type": "city",
                        "speed": 50.0
                    }
                ]
            }
        }
    }


class BatchPredictionResponse(BaseModel):
    """Response model for batch predictions"""
    results: List[PredictionResponse]
    total_predictions: int
    high_risk_count: int
    average_risk_score: float


class LiveDataResponse(BaseModel):
    """Response model for live traffic data"""
    traffic_density: float
    weather: str
    time_of_day: str
    road_type: str
    speed: float
    predicted_risk_score: float
    timestamp: datetime


class PredictionHistory(BaseModel):
    """Model for prediction history"""
    id: Optional[str] = None
    input_data: dict
    output_data: dict
    timestamp: datetime
    api_key: Optional[str] = None

    class Config:
        arbitrary_types_allowed = True


class HealthResponse(BaseModel):
    """Response model for health check"""
    status: str
    timestamp: datetime
    model_loaded: bool
    database_connected: bool
    version: str
    
    model_config = {"protected_namespaces": ()}


class ErrorResponse(BaseModel):
    """Standard error response"""
    error: str
    detail: str
    timestamp: datetime
    request_id: Optional[str] = None


class InsightResponse(BaseModel):
    """Response model for insights and trends"""
    average_risk_score: float
    high_risk_percentage: float
    most_common_weather: str
    peak_risk_hour: str
    safety_recommendations: List[str]
    trend: str  # "increasing", "decreasing", "stable"


class OverrideRequest(BaseModel):
    """Request model for emergency override attempts."""
    user_email: str = Field(..., description="User email")
    user_name: Optional[str] = Field(None, description="User name")
    emergency_reason: str = Field(..., min_length=3, description="Reason for override")
    risk_score: float = Field(..., ge=0, le=100)
    risk_level: str = Field(..., description="Current risk level")
    password_verified: bool = Field(..., description="Whether client-side password recheck passed")


class OverrideStatusResponse(BaseModel):
    """Current standing of a user's override privileges."""
    user_email: str
    user_name: Optional[str] = None
    status: str
    total_override_count: int
    suspicious_override_count: int
    warning_count: int
    reset_requested: bool
    last_override_at: Optional[datetime] = None
    requires_admin_reset: bool
    can_override: bool
    message: str


class OverrideDecisionResponse(OverrideStatusResponse):
    """Response for an override attempt."""
    approved: bool
    suspicious: bool


class OverrideResetRequest(BaseModel):
    """Request from a banned user to ask for admin review."""
    user_email: str = Field(..., description="User email")
    reason: str = Field(..., min_length=5, description="Why access should be restored")


class OverrideAdminResetRequest(BaseModel):
    """Admin action to restore override privileges."""
    user_email: str = Field(..., description="User email")
    admin_note: Optional[str] = Field(None, description="Optional note for audit")


class PendingResetRequest(BaseModel):
    """Pending reset request for admin review."""
    user_email: str
    user_name: Optional[str]
    reset_request_reason: Optional[str]
    last_override_at: Optional[datetime]
