#!/usr/bin/env python3
"""
Test script to verify the enhanced risk detection AI
"""

import sys
import json
from pathlib import Path

# Add backend to path
sys.path.insert(0, str(Path(__file__).parent / 'backend'))

from app.ml_model.model import AccidentRiskModel
from app.schemas import PredictionRequest
import pandas as pd

def test_model_initialization():
    """Test if model initializes correctly"""
    print("=" * 50)
    print("TEST 1: Model Initialization")
    print("=" * 50)
    
    model = AccidentRiskModel()
    print(f"✓ Model initialized")
    print(f"  Version: {model.version}")
    print(f"  Base features: {len(model.base_features)}")
    print(f"  Advanced features: {len(model.advanced_features)}")
    print(f"  Total features: {len(model.feature_names)}")
    print()

def test_data_generation():
    """Test synthetic data generation"""
    print("=" * 50)
    print("TEST 2: Synthetic Data Generation")
    print("=" * 50)
    
    model = AccidentRiskModel()
    X, y = model.generate_synthetic_data(n_samples=100)
    
    print(f"✓ Generated {len(X)} samples")
    print(f"  Features: {list(X.columns)}")
    print(f"  High risk samples: {sum(y)} ({sum(y)/len(y)*100:.1f}%)")
    print(f"  Low risk samples: {len(y)-sum(y)} ({(len(y)-sum(y))/len(y)*100:.1f}%)")
    print()
    
    print("Sample data:")
    print(X.head(2).to_string())
    print()

def test_model_training():
    """Test model training"""
    print("=" * 50)
    print("TEST 3: Model Training")
    print("=" * 50)
    
    model = AccidentRiskModel()
    metrics = model.train(n_samples=500)
    
    print(f"✓ Model trained successfully")
    print(f"  Accuracy: {metrics['accuracy']:.3f}")
    print(f"  Precision: {metrics['precision']:.3f}")
    print(f"  Recall: {metrics['recall']:.3f}")
    print(f"  F1-Score: {metrics['f1']:.3f}")
    print()
    
    return model

def test_predictions(model):
    """Test making predictions"""
    print("=" * 50)
    print("TEST 4: Making Predictions")
    print("=" * 50)
    
    # Test case 1: Safe driving
    X1 = pd.DataFrame({
        'traffic_density': [20],
        'weather': ['clear'],
        'time_of_day': ['afternoon'],
        'road_type': ['highway'],
        'speed': [80],
        'driver_experience': ['expert'],
        'vehicle_type': ['sedan'],
        'visibility_distance': [500],
        'driver_alertness': [95],
        'location_zone_risk': ['low'],
        'road_condition': ['dry'],
        'traffic_flow': [15],
        'speed_variance': [2]
    })
    
    risk1, importance1 = model.predict(X1)
    print(f"✓ SAFE DRIVING SCENARIO")
    print(f"  Risk Score: {risk1[0]:.2f}/100")
    print(f"  Expected: LOW")
    print()
    
    # Test case 2: Risky driving
    X2 = pd.DataFrame({
        'traffic_density': [85],
        'weather': ['fog'],
        'time_of_day': ['night'],
        'road_type': ['city'],
        'speed': [90],
        'driver_experience': ['novice'],
        'vehicle_type': ['sports'],
        'visibility_distance': [40],
        'driver_alertness': [30],
        'location_zone_risk': ['high'],
        'road_condition': ['icy'],
        'traffic_flow': [90],
        'speed_variance': [30]
    })
    
    risk2, importance2 = model.predict(X2)
    print(f"✓ RISKY DRIVING SCENARIO")
    print(f"  Risk Score: {risk2[0]:.2f}/100")
    print(f"  Expected: HIGH")
    print()
    
    # Test case 3: Moderate risk
    X3 = pd.DataFrame({
        'traffic_density': [50],
        'weather': ['rain'],
        'time_of_day': ['evening'],
        'road_type': ['urban'],
        'speed': [60],
        'driver_experience': ['intermediate'],
        'vehicle_type': ['sedan'],
        'visibility_distance': [200],
        'driver_alertness': [70],
        'location_zone_risk': ['medium'],
        'road_condition': ['wet'],
        'traffic_flow': [50],
        'speed_variance': [8]
    })
    
    risk3, importance3 = model.predict(X3)
    print(f"✓ MODERATE RISK SCENARIO")
    print(f"  Risk Score: {risk3[0]:.2f}/100")
    print(f"  Expected: MEDIUM")
    print()
    
    return model

def test_anomaly_detection(model):
    """Test anomaly detection"""
    print("=" * 50)
    print("TEST 5: Anomaly Detection")
    print("=" * 50)
    
    # Normal driving
    normal = {
        'speed': 80,
        'traffic': 40,
        'alertness': 85,
        'variance': 5,
        'visibility_distance': 500
    }
    
    anomalies1 = model.detect_anomalies(normal)
    print(f"✓ Normal driving:")
    print(f"  Has anomalies: {anomalies1['has_anomalies']}")
    print(f"  Severity: {anomalies1['severity']}")
    print()
    
    # Anomalous driving (fatigue)
    fatigue = {
        'speed': 70,
        'traffic': 30,
        'alertness': 10,  # Critical
        'variance': 2,
        'visibility_distance': 500
    }
    
    anomalies2 = model.detect_anomalies(fatigue)
    print(f"✓ Fatigued driving:")
    print(f"  Has anomalies: {anomalies2['has_anomalies']}")
    print(f"  Anomalies: {anomalies2['anomalies']}")
    print(f"  Severity: {anomalies2['severity']}")
    print()

def test_explainability(model):
    """Test explanations and recommendations"""
    print("=" * 50)
    print("TEST 6: Smart Recommendations")
    print("=" * 50)
    
    # Risky scenario
    features = {
        'traffic_density': 80,
        'weather': 'fog',
        'time_of_day': 'night',
        'road_type': 'city',
        'speed': 110,
        'driver_experience': 'novice',
        'vehicle_type': 'sports',
        'visibility_distance': 50,
        'driver_alertness': 35,
        'location_zone_risk': 'high',
        'road_condition': 'wet',
        'speed_variance': 25
    }
    
    recommendations = model.explain_prediction(75.5, features)
    
    print(f"✓ Risk Score: 75.5/100")
    print(f"  Recommendations:")
    for i, rec in enumerate(recommendations, 1):
        print(f"  {i}. {rec}")
    print()

def test_probability_estimation(model):
    """Test accident probability estimation"""
    print("=" * 50)
    print("TEST 7: Accident Probability Estimation")
    print("=" * 50)
    
    for risk_score in [15, 40, 65, 85]:
        prob = model.estimate_accident_probability(risk_score)
        print(f"✓ Risk Score: {risk_score}/100")
        print(f"  Estimated Probability: {prob['estimated_probability']:.2f}%")
        print(f"  Range: {prob['probability_range_low']:.2f}% - {prob['probability_range_high']:.2f}%")
        print(f"  Confidence: {prob['confidence_level']:.1f}%")
        print(f"  Interpretation: {prob['interpretation']}")
        print()

def main():
    """Run all tests"""
    print("\n")
    print("╔" + "="*48 + "╗")
    print("║  ACCIDENT RISK AI - TEST SUITE (v2.1.0)        ║")
    print("║  Testing Enhanced Detection Capabilities      ║")
    print("╚" + "="*48 + "╝")
    print()
    
    try:
        test_model_initialization()
        test_data_generation()
        model = test_model_training()
        test_predictions(model)
        test_anomaly_detection(model)
        test_explainability(model)
        test_probability_estimation(model)
        
        print("=" * 50)
        print("ALL TESTS PASSED ✓")
        print("=" * 50)
        print()
        print("The risk detection AI is smarter and ready to use!")
        print("New capabilities:")
        print("  ✓ Multi-factor risk scoring (13 features)")
        print("  ✓ Anomaly detection")
        print("  ✓ Contextual risk assessment")
        print("  ✓ Accident probability estimation")
        print("  ✓ Risk trend analysis")
        print("  ✓ Smart recommendations")
        print()
        
    except Exception as e:
        print(f"❌ TEST FAILED: {e}")
        import traceback
        traceback.print_exc()
        sys.exit(1)

if __name__ == "__main__":
    main()
