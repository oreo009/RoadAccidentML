"""Database models and initialization."""

from sqlalchemy import create_engine, Column, String, Float, DateTime, JSON, Integer, Boolean
from sqlalchemy.ext.declarative import declarative_base
from sqlalchemy.orm import sessionmaker, Session
from datetime import datetime
import logging

logger = logging.getLogger(__name__)

Base = declarative_base()

# SQLite for simplicity (can be changed to PostgreSQL/MySQL)
DATABASE_URL = "sqlite:///./accident_risk.db"


class PredictionRecord(Base):
    """Database model for storing predictions"""
    __tablename__ = "predictions"
    
    id = Column(Integer, primary_key=True, index=True)
    traffic_density = Column(Float)
    weather = Column(String)
    time_of_day = Column(String)
    road_type = Column(String)
    speed = Column(Float)
    risk_score = Column(Float)
    risk_level = Column(String)
    confidence = Column(Float)
    feature_importance = Column(JSON)
    timestamp = Column(DateTime, default=datetime.utcnow, index=True)
    api_key_hash = Column(String, nullable=True)


class TrafficSimulation(Base):
    """Database model for traffic simulation data"""
    __tablename__ = "traffic_simulations"
    
    id = Column(Integer, primary_key=True, index=True)
    traffic_density = Column(Float)
    weather = Column(String)
    time_of_day = Column(String)
    road_type = Column(String)
    speed = Column(Float)
    predicted_risk = Column(Float)
    timestamp = Column(DateTime, default=datetime.utcnow, index=True)


class OverrideEvent(Base):
    """Audit trail for emergency override attempts."""
    __tablename__ = "override_events"

    id = Column(Integer, primary_key=True, index=True)
    user_email = Column(String, index=True, nullable=False)
    user_name = Column(String, nullable=True)
    emergency_reason = Column(String, nullable=False)
    risk_score = Column(Float, nullable=False)
    risk_level = Column(String, nullable=False)
    password_verified = Column(Boolean, default=False)
    suspicious = Column(Boolean, default=False)
    approved = Column(Boolean, default=False)
    status_after_event = Column(String, nullable=False, default="active")
    message = Column(String, nullable=True)
    timestamp = Column(DateTime, default=datetime.utcnow, index=True)


class OverrideUserStatus(Base):
    """Current user override standing used for warnings and bans."""
    __tablename__ = "override_user_status"

    id = Column(Integer, primary_key=True, index=True)
    user_email = Column(String, unique=True, index=True, nullable=False)
    user_name = Column(String, nullable=True)
    status = Column(String, default="active", nullable=False)
    total_override_count = Column(Integer, default=0)
    suspicious_override_count = Column(Integer, default=0)
    warning_count = Column(Integer, default=0)
    reset_requested = Column(Boolean, default=False)
    reset_request_reason = Column(String, nullable=True)
    last_override_at = Column(DateTime, nullable=True)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)


class DatabaseManager:
    """Database management class"""
    
    def __init__(self, database_url: str = DATABASE_URL):
        self.engine = create_engine(
            database_url,
            connect_args={"check_same_thread": False} if "sqlite" in database_url else {}
        )
        self.SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=self.engine)
        self.Base = Base
    
    def init_db(self):
        """Initialize database"""
        try:
            Base.metadata.create_all(bind=self.engine)
            logger.info("Database initialized successfully")
        except Exception as e:
            logger.error(f"Error initializing database: {str(e)}")
            raise
    
    def get_session(self) -> Session:
        """Get database session"""
        return self.SessionLocal()
    
    def save_prediction(self, session: Session, prediction_data: dict):
        """Save prediction to database"""
        try:
            record = PredictionRecord(**prediction_data)
            session.add(record)
            session.commit()
            session.refresh(record)
            logger.info(f"Prediction saved with ID: {record.id}")
            return record
        except Exception as e:
            session.rollback()
            logger.error(f"Error saving prediction: {str(e)}")
            raise
        finally:
            session.close()
    
    def get_predictions(self, session: Session, limit: int = 50):
        """Get recent predictions"""
        try:
            predictions = session.query(PredictionRecord)\
                .order_by(PredictionRecord.timestamp.desc())\
                .limit(limit)\
                .all()
            return predictions
        except Exception as e:
            logger.error(f"Error retrieving predictions: {str(e)}")
            raise
        finally:
            session.close()
    
    def get_prediction_stats(self, session: Session):
        """Get prediction statistics"""
        try:
            predictions = session.query(PredictionRecord).all()
            
            if not predictions:
                return {
                    'total_predictions': 0,
                    'average_risk_score': 0,
                    'high_risk_count': 0,
                    'medium_risk_count': 0,
                    'low_risk_count': 0
                }
            
            high_risk = sum(1 for p in predictions if p.risk_level == 'High')
            medium_risk = sum(1 for p in predictions if p.risk_level == 'Medium')
            low_risk = sum(1 for p in predictions if p.risk_level == 'Low')
            
            return {
                'total_predictions': len(predictions),
                'average_risk_score': sum(p.risk_score for p in predictions) / len(predictions),
                'high_risk_count': high_risk,
                'medium_risk_count': medium_risk,
                'low_risk_count': low_risk,
                'high_risk_percentage': (high_risk / len(predictions)) * 100 if predictions else 0
            }
        except Exception as e:
            logger.error(f"Error getting stats: {str(e)}")
            raise
        finally:
            session.close()
    
    def save_traffic_simulation(self, session: Session, sim_data: dict):
        """Save traffic simulation data"""
        try:
            record = TrafficSimulation(**sim_data)
            session.add(record)
            session.commit()
            return record
        except Exception as e:
            session.rollback()
            logger.error(f"Error saving simulation: {str(e)}")
            raise
        finally:
            session.close()
