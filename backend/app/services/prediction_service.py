"""
Business logic and services
"""

import pandas as pd
import numpy as np
from typing import List, Dict, Tuple
from datetime import datetime, timedelta
from sqlalchemy.orm import Session
from collections import deque
import logging

from app.schemas import PredictionRequest, PredictionResponse, InsightResponse
from app.ml_model.model import AccidentRiskModel
from app.models.database import PredictionRecord

logger = logging.getLogger(__name__)


class PredictionService:
    """Service for making predictions with advanced analysis"""
    
    def __init__(self, model: AccidentRiskModel):
        self.model = model
        self.prediction_history = deque(maxlen=50)  # Track recent predictions
    
    def predict(self, request: PredictionRequest) -> PredictionResponse:
        """Make a single prediction with advanced analysis"""
        try:
            # Prepare data - handle both base and advanced features
            features_dict = request.dict(exclude_none=True)
            
            # Build feature dataframe with defaults for missing advanced features
            feature_data = {
                'traffic_density': [request.traffic_density],
                'weather': [request.weather],
                'time_of_day': [request.time_of_day],
                'road_type': [request.road_type],
                'speed': [request.speed],
                # Advanced features with sensible defaults
                'driver_experience': [features_dict.get('driver_experience', 'intermediate')],
                'vehicle_type': [features_dict.get('vehicle_type', 'sedan')],
                'visibility_distance': [features_dict.get('visibility_distance', 500)],
                'driver_alertness': [features_dict.get('driver_alertness', 85)],
                'location_zone_risk': [features_dict.get('location_zone_risk', 'low')],
                'road_condition': [features_dict.get('road_condition', 'dry')],
                'traffic_flow': [features_dict.get('traffic_flow', request.traffic_density * 0.8)],
                'speed_variance': [features_dict.get('speed_variance', 5)]
            }
            
            # Ensure no None values are forwarded into the model
            for key, value in feature_data.items():
                if value[0] is None:
                    if key == 'traffic_flow':
                        feature_data[key] = [request.traffic_density * 0.8]
                    elif key == 'speed_variance':
                        feature_data[key] = [5]
                    elif key == 'visibility_distance':
                        feature_data[key] = [500]
                    elif key == 'driver_alertness':
                        feature_data[key] = [85]
                    else:
                        feature_data[key] = ['unknown']
            
            X = pd.DataFrame(feature_data)
            
            # Get prediction
            risk_scores, feature_importance = self.model.predict(X)
            risk_score = float(risk_scores[0])
            
            # Determine risk level
            if risk_score < 35:
                risk_level = "Low"
            elif risk_score < 70:
                risk_level = "Medium"
            else:
                risk_level = "High"
            
            # Get feature importance dict
            feature_importance_dict = dict(feature_importance) if isinstance(feature_importance, dict) else {}
            
            # Generate advanced recommendations
            recommendations = self.model.explain_prediction(risk_score, features_dict)
            
            # Detect anomalies
            anomalies = self.model.detect_anomalies(features_dict)
            
            # Get contextual risk assessment
            contextual_risk = self.model.get_contextual_risk_level(risk_score, features_dict)
            
            # Estimate accident probability
            accident_prob = self.model.estimate_accident_probability(risk_score)
            
            # Add anomaly alerts to recommendations if present
            if anomalies['has_anomalies']:
                recommendations = anomalies['anomalies'] + recommendations
            
            # Calculate dynamic confidence
            confidence = min(85 + (abs(risk_score - 50) / 50) * 15, 99.9)
            if anomalies['has_anomalies']:
                confidence = min(confidence, 92)  # Lower confidence when anomalies present
            
            # Store in history for trend analysis
            prediction_record = {
                'risk_score': risk_score,
                'risk_level': risk_level,
                'timestamp': datetime.utcnow()
            }
            self.prediction_history.append(prediction_record)
            
            # Analyze trends
            trend_analysis = self.model.analyze_risk_trend(list(self.prediction_history))
            
            response = PredictionResponse(
                risk_score=round(risk_score, 2),
                risk_level=risk_level,
                confidence=round(confidence, 2),
                recommendations=recommendations,
                feature_importance=feature_importance_dict,
                model_version=self.model.version,
                anomaly_detection=anomalies,
                contextual_risk_assessment=contextual_risk,
                accident_probability=accident_prob,
                risk_trend=trend_analysis
            )
            
            logger.info(f"Prediction made: risk_score={risk_score}, risk_level={risk_level}, anomalies={anomalies['has_anomalies']}")
            return response
            
        except Exception as e:
            logger.error(f"Error making prediction: {str(e)}")
            raise
    
    def batch_predict(self, requests: List[PredictionRequest]) -> List[PredictionResponse]:
        """Make multiple predictions"""
        results = []
        for req in requests:
            try:
                result = self.predict(req)
                results.append(result)
            except Exception as e:
                logger.error(f"Error in batch prediction: {str(e)}")
                continue
        return results


class DataAnalysisService:
    """Service for analyzing prediction data"""
    
    @staticmethod
    def get_insights(session: Session) -> InsightResponse:
        """Get insights from prediction history"""
        try:
            predictions = session.query(PredictionRecord).all()
            
            if not predictions:
                return InsightResponse(
                    average_risk_score=0,
                    high_risk_percentage=0,
                    most_common_weather="clear",
                    peak_risk_hour="14:00",
                    safety_recommendations=["No data available yet"],
                    trend="stable"
                )
            
            # Calculate metrics
            risk_scores = [p.risk_score for p in predictions]
            average_risk = np.mean(risk_scores)
            high_risk_count = sum(1 for p in predictions if p.risk_level == "High")
            high_risk_percentage = (high_risk_count / len(predictions)) * 100
            
            # Most common weather
            weather_counts = {}
            for p in predictions:
                weather_counts[p.weather] = weather_counts.get(p.weather, 0) + 1
            most_common_weather = max(weather_counts, key=weather_counts.get)
            
            # Peak risk hour
            hour_risks = {}
            for p in predictions:
                hour = p.timestamp.hour
                hour_risks[hour] = hour_risks.get(hour, 0) + p.risk_score
            peak_hour = max(hour_risks, key=hour_risks.get)
            peak_risk_hour = f"{peak_hour:02d}:00"
            
            # Trend calculation
            recent = predictions[-10:] if len(predictions) >= 10 else predictions
            recent_avg = np.mean([p.risk_score for p in recent])
            older = predictions[:-10] if len(predictions) >= 10 else []
            older_avg = np.mean([p.risk_score for p in older]) if older else recent_avg
            
            if recent_avg > older_avg * 1.05:
                trend = "increasing"
            elif recent_avg < older_avg * 0.95:
                trend = "decreasing"
            else:
                trend = "stable"
            
            # Safety recommendations
            safety_recommendations = []
            if high_risk_percentage > 40:
                safety_recommendations.append("High number of high-risk predictions detected")
            if average_risk > 60:
                safety_recommendations.append("Overall risk levels are elevated")
            if most_common_weather in ['rain', 'fog', 'snow']:
                safety_recommendations.append(f"Adverse weather ({most_common_weather}) increases risk")
            
            if not safety_recommendations:
                safety_recommendations.append("Generally safe driving conditions")
            
            return InsightResponse(
                average_risk_score=round(average_risk, 2),
                high_risk_percentage=round(high_risk_percentage, 2),
                most_common_weather=most_common_weather,
                peak_risk_hour=peak_risk_hour,
                safety_recommendations=safety_recommendations,
                trend=trend
            )
            
        except Exception as e:
            logger.error(f"Error analyzing data: {str(e)}")
            raise
    
    @staticmethod
    def get_risk_trend(session: Session, hours: int = 24) -> Dict:
        """Get risk trend over specified hours"""
        try:
            cutoff_time = datetime.utcnow() - timedelta(hours=hours)
            predictions = session.query(PredictionRecord)\
                .filter(PredictionRecord.timestamp >= cutoff_time)\
                .order_by(PredictionRecord.timestamp)\
                .all()
            
            if not predictions:
                return {'trend': [], 'message': 'No data available'}
            
            # Group by hour
            hourly_data = {}
            for p in predictions:
                hour_key = p.timestamp.strftime('%Y-%m-%d %H:00')
                if hour_key not in hourly_data:
                    hourly_data[hour_key] = {'risks': [], 'count': 0}
                hourly_data[hour_key]['risks'].append(p.risk_score)
                hourly_data[hour_key]['count'] += 1
            
            # Calculate averages
            trend = [
                {
                    'time': hour_key,
                    'average_risk': round(np.mean(data['risks']), 2),
                    'count': data['count']
                }
                for hour_key, data in sorted(hourly_data.items())
            ]
            
            return {'trend': trend}
            
        except Exception as e:
            logger.error(f"Error calculating trend: {str(e)}")
            raise
    
    @staticmethod
    def get_weather_impact(session: Session) -> Dict:
        """Analyze impact of weather on risk"""
        try:
            predictions = session.query(PredictionRecord).all()
            
            if not predictions:
                return {}
            
            weather_stats = {}
            for p in predictions:
                if p.weather not in weather_stats:
                    weather_stats[p.weather] = {'risks': [], 'count': 0}
                weather_stats[p.weather]['risks'].append(p.risk_score)
                weather_stats[p.weather]['count'] += 1
            
            result = {}
            for weather, stats in weather_stats.items():
                result[weather] = {
                    'average_risk': round(np.mean(stats['risks']), 2),
                    'count': stats['count'],
                    'percentage': round((stats['count'] / len(predictions)) * 100, 2)
                }
            
            return result
            
        except Exception as e:
            logger.error(f"Error analyzing weather impact: {str(e)}")
            raise
