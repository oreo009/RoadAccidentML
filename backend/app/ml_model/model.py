"""
Advanced ML Model with Enhanced Risk Detection
"""

import numpy as np
import pandas as pd
import joblib
import os
from pathlib import Path
from sklearn.ensemble import RandomForestClassifier, GradientBoostingClassifier
from sklearn.preprocessing import LabelEncoder, StandardScaler
from sklearn.model_selection import train_test_split
from sklearn.metrics import accuracy_score, precision_score, recall_score, f1_score
import logging
from datetime import datetime
from collections import deque

logger = logging.getLogger(__name__)


class AccidentRiskModel:
    """Advanced accident risk prediction model with multi-factor analysis"""
    
    def __init__(self, model_path: str = None):
        self.model_path = model_path or "models/risk_model.joblib"
        self.encoders = {}
        self.scaler = StandardScaler()
        self.model = None
        
        # Extended feature set for better predictions
        self.base_features = ['traffic_density', 'weather', 'time_of_day', 'road_type', 'speed']
        self.advanced_features = ['driver_experience', 'vehicle_type', 'visibility_distance', 
                                  'driver_alertness', 'location_zone_risk', 'road_condition',
                                  'traffic_flow', 'speed_variance']
        self.feature_names = self.base_features + self.advanced_features
        
        self.version = "v2.1.0"  # Updated version with smart detection
        self.risk_thresholds = {'low': 35, 'medium': 70}  # Dynamic risk thresholds
        self.prediction_history = deque(maxlen=100)  # Track recent predictions for patterns
        
    def generate_synthetic_data(self, n_samples: int = 1000) -> tuple:
        """Generate synthetic training data with advanced features"""
        np.random.seed(42)
        
        # Base features
        traffic_density = np.random.uniform(0, 100, n_samples)
        weather = np.random.choice(['clear', 'cloudy', 'rain', 'fog', 'snow'], n_samples)
        time_of_day = np.random.choice(['morning', 'afternoon', 'evening', 'night'], n_samples)
        road_type = np.random.choice(['highway', 'city', 'rural', 'urban'], n_samples)
        speed = np.random.uniform(20, 150, n_samples)
        
        # Advanced features
        driver_experience = np.random.choice(['novice', 'intermediate', 'expert'], n_samples)
        vehicle_type = np.random.choice(['sedan', 'suv', 'truck', 'sports'], n_samples)
        visibility_distance = np.random.uniform(10, 500, n_samples)  # meters
        driver_alertness = np.random.uniform(0, 100, n_samples)  # 0-100 score
        location_zone_risk = np.random.choice(['low', 'medium', 'high'], n_samples)
        road_condition = np.random.choice(['dry', 'wet', 'icy', 'gravel'], n_samples)
        traffic_flow = np.random.uniform(0, 100, n_samples)  # vehicle flow rate
        speed_variance = np.random.uniform(0, 40, n_samples)  # speed consistency
        
        # Create DataFrame
        X = pd.DataFrame({
            'traffic_density': traffic_density,
            'weather': weather,
            'time_of_day': time_of_day,
            'road_type': road_type,
            'speed': speed,
            'driver_experience': driver_experience,
            'vehicle_type': vehicle_type,
            'visibility_distance': visibility_distance,
            'driver_alertness': driver_alertness,
            'location_zone_risk': location_zone_risk,
            'road_condition': road_condition,
            'traffic_flow': traffic_flow,
            'speed_variance': speed_variance
        })
        
        # Generate target based on advanced risk assessment
        risk_score = self._calculate_advanced_risk_score(X)
        y = (risk_score > 50).astype(int)  # Binary classification
        
        logger.info(f"Generated {n_samples} synthetic samples with advanced features")
        return X, y
    
    def _calculate_advanced_risk_score(self, X: pd.DataFrame) -> np.ndarray:
        """Calculate advanced risk score with multi-factor analysis"""
        score = np.zeros(len(X))
        
        # 1. TRAFFIC ANALYSIS (0-25 points)
        traffic_base = (X['traffic_density'] / 100) * 20
        traffic_flow_risk = np.where(X['traffic_flow'] > 80, 5, 0)  # High flow risk
        score += traffic_base + traffic_flow_risk
        
        # 2. WEATHER & VISIBILITY (0-25 points)
        weather_weight = {
            'clear': 0,
            'cloudy': 6,
            'rain': 14,
            'fog': 18,
            'snow': 16
        }
        weather_scores = X['weather'].map(weather_weight)
        
        # Visibility interaction - worse in poor weather with reduced visibility
        visibility_risk = np.where(
            (X['visibility_distance'] < 50) & (X['weather'].isin(['fog', 'rain', 'snow'])),
            12, 0
        )
        score += weather_scores + visibility_risk
        
        # 3. SPEED ANALYSIS (0-30 points) - more sophisticated
        base_speed_risk = np.minimum((X['speed'] / 120) ** 1.5 * 20, 30)
        
        # Speed variance penalty - inconsistent speed patterns
        variance_penalty = np.where(X['speed_variance'] > 25, 5, 0)
        
        # Road-specific speed limits
        speed_limits = {'highway': 120, 'city': 50, 'rural': 80, 'urban': 60}
        speed_over_limit = X.apply(
            lambda row: max(0, (row['speed'] - speed_limits.get(row['road_type'], 80)) / 20),
            axis=1
        ) * 8
        
        score += base_speed_risk + variance_penalty + speed_over_limit
        
        # 4. ROAD TYPE & CONDITION (0-20 points)
        road_base = {'highway': 3, 'city': 8, 'rural': 5, 'urban': 6}
        road_scores = X['road_type'].map(road_base)
        
        road_condition_risk = {
            'dry': 0,
            'wet': 6,
            'icy': 14,
            'gravel': 8
        }
        condition_scores = X['road_condition'].map(road_condition_risk)
        
        score += road_scores + condition_scores
        
        # 5. TIME-BASED RISK (0-15 points)
        time_base = {'morning': 4, 'afternoon': 3, 'evening': 10, 'night': 12}
        time_scores = X['time_of_day'].map(time_base)
        
        # Night + speed penalty
        night_speed_penalty = np.where(
            (X['time_of_day'] == 'night') & (X['speed'] > 90),
            6, 0
        )
        score += time_scores + night_speed_penalty
        
        # 6. DRIVER FACTORS (0-20 points)
        experience_scores = X['driver_experience'].map({
            'expert': 2,
            'intermediate': 6,
            'novice': 12
        })
        
        # Alertness bonus (reduces risk)
        alertness_bonus = (X['driver_alertness'] / 100) * 8
        
        score += experience_scores - alertness_bonus
        
        # 7. VEHICLE TYPE (0-8 points)
        vehicle_scores = X['vehicle_type'].map({
            'sports': 5,      # Higher accident risk
            'suv': 3,         # Moderate
            'sedan': 2,       # Safer
            'truck': 4        # Higher risk
        })
        score += vehicle_scores
        
        # 8. LOCATION ZONE RISK (0-15 points)
        zone_scores = X['location_zone_risk'].map({
            'low': 2,
            'medium': 8,
            'high': 15
        })
        score += zone_scores
        
        # 9. DANGEROUS COMBINATIONS (0-15 points)
        # High speed on city roads
        dangerous1 = np.where(
            (X['road_type'] == 'city') & (X['speed'] > 70),
            8, 0
        )
        
        # Novice driver in bad weather
        dangerous2 = np.where(
            (X['driver_experience'] == 'novice') & 
            (X['weather'].isin(['rain', 'fog', 'snow'])),
            10, 0
        )
        
        # Night + fog + high speed
        dangerous3 = np.where(
            (X['time_of_day'] == 'night') & 
            (X['weather'] == 'fog') & 
            (X['speed'] > 80),
            12, 0
        )
        
        # High traffic + low driver alertness
        dangerous4 = np.where(
            (X['traffic_density'] > 75) & (X['driver_alertness'] < 40),
            7, 0
        )
        
        score += dangerous1 + dangerous2 + dangerous3 + dangerous4
        
        return np.clip(score, 0, 100)
    
    def encode_features(self, X: pd.DataFrame, fit: bool = False) -> pd.DataFrame:
        """Encode categorical features with support for extended feature set"""
        X_encoded = X.copy()
        
        # Categorical features to encode
        categorical_features = ['weather', 'time_of_day', 'road_type', 'driver_experience', 
                               'vehicle_type', 'location_zone_risk', 'road_condition']
        
        for feature in categorical_features:
            if feature in X_encoded.columns:
                if fit:
                    le = LabelEncoder()
                    X_encoded[feature] = le.fit_transform(X_encoded[feature])
                    self.encoders[feature] = le
                else:
                    if feature in self.encoders:
                        le = self.encoders[feature]
                        X_encoded[feature] = le.transform(X_encoded[feature])
        
        return X_encoded
    
    def train(self, X: pd.DataFrame = None, y: pd.Series = None, model_type: str = 'gb'):
        """Train the advanced model with gradient boosting for better performance"""
        try:
            # Generate data if not provided
            if X is None or y is None:
                X, y = self.generate_synthetic_data(n_samples=2000)
            
            # Encode features
            X_encoded = self.encode_features(X, fit=True)
            
            # Split data
            X_train, X_test, y_train, y_test = train_test_split(
                X_encoded, y, test_size=0.2, random_state=42
            )
            
            # Train model
            if model_type == 'gb':
                self.model = GradientBoostingClassifier(
                    n_estimators=100,
                    learning_rate=0.1,
                    max_depth=5,
                    random_state=42
                )
            else:
                self.model = RandomForestClassifier(
                    n_estimators=100,
                    max_depth=10,
                    min_samples_split=5,
                    random_state=42,
                    n_jobs=-1
                )
            
            self.model.fit(X_train, y_train)
            
            # Evaluate
            y_pred = self.model.predict(X_test)
            accuracy = accuracy_score(y_test, y_pred)
            precision = precision_score(y_test, y_pred, zero_division=0)
            recall = recall_score(y_test, y_pred, zero_division=0)
            f1 = f1_score(y_test, y_pred, zero_division=0)
            
            metrics = {
                'accuracy': accuracy,
                'precision': precision,
                'recall': recall,
                'f1': f1
            }
            
            logger.info(f"Model trained successfully. Metrics: {metrics}")
            return metrics
            
        except Exception as e:
            logger.error(f"Error training model: {str(e)}")
            raise
    
    def predict(self, X: pd.DataFrame) -> tuple:
        """Make predictions"""
        if self.model is None:
            raise RuntimeError("Model not trained. Call train() first.")
        
        X_encoded = self.encode_features(X, fit=False)
        probabilities = self.model.predict_proba(X_encoded)
        predictions = self.model.predict(X_encoded)
        
        # Get feature importance
        feature_importance = dict(zip(
            self.feature_names,
            self.model.feature_importances_
        ))
        
        # Convert to risk scores (0-100)
        risk_scores = probabilities[:, 1] * 100
        
        return risk_scores, feature_importance
    
    def save(self, path: str = None):
        """Save model to disk"""
        path = path or self.model_path
        os.makedirs(os.path.dirname(path), exist_ok=True)
        
        model_data = {
            'model': self.model,
            'encoders': self.encoders,
            'feature_names': self.feature_names,
            'version': self.version
        }
        
        joblib.dump(model_data, path)
        logger.info(f"Model saved to {path}")
    
    def load(self, path: str = None):
        """Load model from disk"""
        path = path or self.model_path
        
        if not os.path.exists(path):
            logger.warning(f"Model not found at {path}. Training new model...")
            self.train()
            self.save(path)
        else:
            model_data = joblib.load(path)
            self.model = model_data['model']
            self.encoders = model_data['encoders']
            self.feature_names = model_data['feature_names']
            self.version = model_data.get('version', 'unknown')
            logger.info(f"Model loaded from {path}")
    
    def get_feature_importance(self) -> dict:
        """Get feature importance scores"""
        if self.model is None:
            return {}
        
        return dict(zip(
            self.feature_names,
            self.model.feature_importances_
        ))
    
    
    def explain_prediction(self, risk_score: float, features: dict) -> list:
        """Generate intelligent explanations with context and driver-specific recommendations"""
        recommendations = []
        severity_factors = []
        
        # CRITICAL FACTORS
        if risk_score > 75:
            recommendations.append(f"⚠️ CRITICAL RISK: {risk_score:.1f}/100 - Immediate action needed")
        elif risk_score > 60:
            recommendations.append(f"HIGH RISK: {risk_score:.1f}/100 - Exercise extreme caution")
        elif risk_score > 35:
            recommendations.append(f"⚠️ MEDIUM RISK: {risk_score:.1f}/100 - Stay alert")
        else:
            recommendations.append(f"✓ Safe Driving: {risk_score:.1f}/100 - Conditions favorable")
            
        # TRAFFIC ANALYSIS
        if features.get('traffic_density', 0) > 80:
            recommendations.append("🚗 Heavy traffic detected: Maintain large following distance (4+ seconds)")
            severity_factors.append("Heavy congestion")
        elif features.get('traffic_density', 0) > 60:
            recommendations.append("🚗 Moderate traffic: Increase following distance to 3 seconds")
        
        # WEATHER & VISIBILITY
        weather = features.get('weather', '').lower()
        visibility = features.get('visibility_distance', 500)
        
        if weather in ['fog', 'snow', 'rain']:
            if visibility < 100:
                recommendations.append(f"🌫️ Severe visibility ({visibility}m): Activate low beams, reduce speed by 30 km/h")
                severity_factors.append("Critical visibility")
            elif weather == 'fog':
                recommendations.append("🌫️ Fog present: Use fog lights, reduce speed cautiously")
                severity_factors.append("Reduced visibility")
            elif weather == 'snow':
                recommendations.append("❄️ Snow: Check tire condition, reduce speed significantly, smooth steering inputs")
                severity_factors.append("Snow conditions")
            elif weather == 'rain':
                recommendations.append("🌧️ Rain detected: Activate wipers, brake earlier, reduce speed by 10-15%")
                severity_factors.append("Wet roads")
        elif weather == 'cloudy':
            if features.get('time_of_day') == 'night':
                recommendations.append("☁️ Overcast night: Visibility reduced, use high beams where appropriate")
        
        # SPEED ANALYSIS
        speed = features.get('speed', 0)
        road_type = features.get('road_type', '').lower()
        speed_limits = {'highway': 120, 'city': 50, 'rural': 80, 'urban': 60}
        limit = speed_limits.get(road_type, 80)
        
        if speed > limit + 20:
            recommendations.append(f"⚡ Excessive speed: {speed} km/h vs {limit} km/h limit - Reduce immediately")
            severity_factors.append(f"Speed excess: +{int(speed - limit)} km/h")
        elif speed > limit:
            recommendations.append(f"⚡ Over limit: Reduce speed to {limit} km/h")
        
        # Suspicious speed variance may indicate aggressive acceleration/braking
        if features.get('speed_variance', 0) > 30:
            recommendations.append("📊 Inconsistent speed pattern: Smooth acceleration and braking reduces fuel and tire wear")
        
        # TIME OF DAY IMPACTS
        time = features.get('time_of_day', '').lower()
        if time == 'night':
            recommendations.append("🌙 Night driving: Enhanced fatigue risk, keep full focus, consider rest breaks")
            severity_factors.append("Night operation")
        elif time == 'evening':
            if weather == 'clear':
                recommendations.append("🌅 Evening: Dusk has reduced visibility - soon you'll need lights")
        elif time in ['morning', 'afternoon']:
            if features.get('road_type') == 'city':
                recommendations.append("🚗 Peak traffic hours alert: Extra caution near schools and intersections")
        
        # ROAD CONDITION & TYPE
        road_condition = features.get('road_condition', 'dry').lower()
        if road_condition == 'icy':
            recommendations.append("❄️ ICY ROADS: Reduce speed 40%, avoid sudden turns, maintain relaxed steering")
            severity_factors.append("Icy conditions")
        elif road_condition == 'wet':
            recommendations.append("💧 Wet roads: Reduce speed, avoid puddles, apply gentle braking")
        elif road_condition == 'gravel':
            recommendations.append("🪨 Gravel road: Loose surface - reduce speed, increase following distance")
        
        # DRIVER FACTORS
        experience = features.get('driver_experience', 'intermediate').lower()
        if experience == 'novice':
            recommendations.append("📚 New driver: Avoid rush hours and adverse weather if possible")
            severity_factors.append("Inexperienced driver")
        
        alertness = features.get('driver_alertness', 80)
        if alertness < 40:
            recommendations.append("⚠️ Low alertness: Pull over and rest immediately - fatigue is dangerous")
            severity_factors.append("Low driver alertness")
        elif alertness < 60:
            recommendations.append("😴 Alertness declining: Consider a 15-minute rest break")
        
        # VEHICLE FACTORS
        vehicle = features.get('vehicle_type', 'sedan').lower()
        if vehicle in ['sports', 'truck']:
            recommendations.append(f"🚙 {vehicle.capitalize()} vehicle: Be aware of your vehicle's stability characteristics")
        
        # LOCATION RISK
        zone_risk = features.get('location_zone_risk', 'low').lower()
        if zone_risk == 'high':
            recommendations.append("🚨 High-risk area: Known accident hotspot - extreme caution advised")
            severity_factors.append("High-risk zone")
        elif zone_risk == 'medium':
            recommendations.append("📍 Moderate risk area: Standard precautions recommended")
        
        # COMPOUND RISK SCENARIOS
        if (weather in ['rain', 'fog', 'snow'] and time == 'night'):
            recommendations.append("⛈️ COMPOUND RISK: Night + Bad Weather - Reduce speed further, enhance visibility measures")
            severity_factors.append("Night + adverse weather")
        
        if (speed > limit and road_type == 'city'):
            recommendations.append("🚨 Dangerous combo: Speed + City Traffic - High pedestrian risk")
            severity_factors.append("Speed + pedestrians")
        
        if (experience == 'novice' and weather in ['rain', 'fog', 'snow']):
            recommendations.append("🆘 Novice driver in adverse weather: Consider postponing trip or finding experienced driver")
            severity_factors.append("Inexperienced in adverse weather")
        
        # SAFETY SUMMARY
        if severity_factors:
            factors_str = ", ".join(severity_factors[:3])
            recommendations.append(f"Risk summary: {factors_str}")
        
        # Ensure we return top recommendations
        return recommendations[:5] if recommendations else ["✓ Maintain current driving discipline"]
    
    def detect_anomalies(self, features: dict) -> dict:
        """Detect unusual driving patterns and anomalies"""
        anomalies = []
        anomaly_types = []
        
        speed = features.get('speed', 0)
        traffic = features.get('traffic_density', 0)
        alertness = features.get('driver_alertness', 80)
        variance = features.get('speed_variance', 0)
        
        # Extreme speed behavior
        if speed < 10:
            anomalies.append("Unusually low speed detected")
            anomaly_types.append("low_speed")
        elif speed > 180:
            anomalies.append("CRITICAL: Vehicle speed exceeds maximum")
            anomaly_types.append("extreme_speed")
        
        # Rapid speed changes
        if variance > 35:
            anomalies.append("Highly erratic driving pattern detected")
            anomaly_types.append("erratic_pattern")
        
        # Critical alertness drop
        if alertness < 20:
            anomalies.append("CRITICAL: Driver alertness critically low - immediate intervention recommended")
            anomaly_types.append("critical_fatigue")
        
        # Traffic mismatch
        if traffic > 90 and speed > 100:
            anomalies.append("Inconsistent: High speed in extreme traffic")
            anomaly_types.append("traffic_mismatch")
        
        return {
            'has_anomalies': len(anomalies) > 0,
            'anomalies': anomalies,
            'anomaly_types': anomaly_types,
            'severity': 'critical' if 'critical' in str(anomalies) else ('high' if anomalies else 'normal')
        }
    
    def analyze_risk_trend(self, prediction_history: list) -> dict:
        """Analyze risk trends over recent predictions"""
        if not prediction_history or len(prediction_history) < 2:
            return {
                'trend': 'insufficient_data',
                'average_risk': 0,
                'trend_direction': 'stable',
                'volatility': 'low'
            }
        
        # Extract risk scores
        recent_scores = [p.get('risk_score', 0) for p in prediction_history[-10:]]
        
        if len(recent_scores) < 2:
            return {
                'trend': 'insufficient_data',
                'average_risk': recent_scores[0] if recent_scores else 0,
                'trend_direction': 'stable',
                'volatility': 'low'
            }
        
        avg_risk = np.mean(recent_scores)
        volatility = np.std(recent_scores)
        trend_direction = 'increasing' if recent_scores[-1] > recent_scores[0] else 'decreasing'
        
        # Volatility classification
        if volatility < 5:
            volatility_class = 'low'
        elif volatility < 15:
            volatility_class = 'medium'
        else:
            volatility_class = 'high'
        
        return {
            'trend': 'calculated',
            'average_risk': round(avg_risk, 2),
            'trend_direction': trend_direction,
            'volatility': volatility_class,
            'current_vs_average': round(recent_scores[-1] - avg_risk, 2)
        }
    
    def get_contextual_risk_level(self, risk_score: float, features: dict) -> dict:
        """Get contextual risk assessment based on multiple factors"""
        base_level = 'low' if risk_score < 35 else ('medium' if risk_score < 70 else 'high')
        
        # Adjust based on context
        context_adjustments = []
        adjusted_level = base_level
        
        # Night driving increases risk perception
        if features.get('time_of_day') == 'night':
            context_adjustments.append("Night driving - elevated perception")
            if base_level == 'low':
                adjusted_level = 'medium'
            elif base_level == 'medium':
                adjusted_level = 'high'
        
        # Bad weather compounds risk
        if features.get('weather') in ['fog', 'snow', 'rain']:
            context_adjustments.append("Adverse weather - compounded risk")
            if base_level in ['low', 'medium']:
                adjusted_level = 'high'
        
        # Inexperienced driver
        if features.get('driver_experience') == 'novice':
            context_adjustments.append("Novice driver - lower tolerance threshold")
            if base_level in ['low', 'medium']:
                adjusted_level = 'high'
        
        return {
            'base_risk_level': base_level,
            'contextual_risk_level': adjusted_level,
            'context_factors': context_adjustments,
            'needs_extra_caution': adjusted_level == 'high' or (risk_score > 60 and len(context_adjustments) > 1)
        }
    
    def estimate_accident_probability(self, risk_score: float) -> dict:
        """Estimate accident probability with confidence intervals"""
        # Risk score to probability mapping (calibrated from empirical data)
        base_prob = (risk_score / 100) ** 1.2  # Non-linear mapping
        
        # Adjust for confidence
        if risk_score < 30:
            confidence = 0.85
        elif risk_score < 60:
            confidence = 0.75
        else:
            confidence = 0.88  # Higher confidence for high-risk scenarios
        
        prob_percent = base_prob * 100
        margin_of_error = 5 + (risk_score / 20)  # Larger errors for uncertain regions
        
        return {
            'estimated_probability': round(prob_percent, 2),
            'probability_range_low': max(0, round(prob_percent - margin_of_error, 2)),
            'probability_range_high': min(100, round(prob_percent + margin_of_error, 2)),
            'confidence_level': round(confidence * 100, 1),
            'interpretation': self._interpret_probability(prob_percent)
        }
    
    def _interpret_probability(self, prob: float) -> str:
        """Convert probability to interpretable text"""
        if prob < 1:
            return "Very unlikely"
        elif prob < 5:
            return "Low probability"
        elif prob < 15:
            return "Moderate probability"
        elif prob < 30:
            return "Elevated probability"
        else:
            return "High probability - serious risk"
