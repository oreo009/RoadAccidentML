#!/usr/bin/env python
"""
Quick verification script to test backend setup
Run this after installation to verify everything works
"""

import sys
import subprocess
from pathlib import Path
import pandas as pd

# Fix encoding for Windows console
if sys.platform == 'win32':
    sys.stdout.reconfigure(encoding='utf-8')

def check_python_version():
    """Check Python version"""
    print("✓ Checking Python version...")
    version = sys.version_info
    if version.major >= 3 and version.minor >= 9:
        print(f"  ✓ Python {version.major}.{version.minor}.{version.micro} - OK")
        return True
    else:
        print(f"  ✗ Python {version.major}.{version.minor} - Requires 3.9+")
        return False

def check_dependencies():
    """Check if all dependencies are installed"""
    print("\n✓ Checking dependencies...")
    required = [
        'fastapi', 'uvicorn', 'sqlalchemy', 'pandas', 'numpy',
        'scikit-learn', 'pydantic', 'joblib'
    ]
    
    try:
        import pkg_resources
        installed = {pkg.key for pkg in pkg_resources.working_set}
        
        all_ok = True
        for pkg in required:
            if pkg in installed:
                print(f"  ✓ {pkg}")
            else:
                print(f"  ✗ {pkg} - Not installed")
                all_ok = False
        
        return all_ok
    except Exception as e:
        print(f"  ✗ Error checking dependencies: {e}")
        return False

def check_directories():
    """Check required directories exist"""
    print("\n✓ Checking directory structure...")
    dirs = [
        'app', 'app/models', 'app/routes', 'app/services',
        'app/utils', 'app/ml_model', 'logs', 'data', 'models'
    ]
    
    all_ok = True
    for dir_name in dirs:
        path = Path(dir_name)
        if path.exists() and path.is_dir():
            print(f"  ✓ {dir_name}/")
        else:
            print(f"  ✗ {dir_name}/ - Not found")
            all_ok = False
    
    return all_ok

def check_files():
    """Check required files exist"""
    print("\n✓ Checking required files...")
    files = [
        'app/__init__.py', 'app/main.py', 'app/schemas.py',
        'app/security.py', 'app/routes/predictions.py',
        'app/routes/health.py', 'app/models/database.py',
        'app/services/prediction_service.py', 'app/ml_model/model.py',
        'app/utils/cache.py', 'app/utils/logging_config.py',
        'requirements.txt', 'README.md', '.env.example'
    ]
    
    all_ok = True
    for file_name in files:
        path = Path(file_name)
        if path.exists() and path.is_file():
            size = path.stat().st_size
            print(f"  ✓ {file_name} ({size:,} bytes)")
        else:
            print(f"  ✗ {file_name} - Not found")
            all_ok = False
    
    return all_ok

def check_imports():
    """Check if key modules can be imported"""
    print("\n✓ Checking module imports...")
    
    try:
        from app.schemas import PredictionRequest, PredictionResponse
        print("  ✓ app.schemas imported")
    except Exception as e:
        print(f"  ✗ app.schemas import failed: {e}")
        return False
    
    try:
        from app.security import verify_api_key
        print("  ✓ app.security imported")
    except Exception as e:
        print(f"  ✗ app.security import failed: {e}")
        return False
    
    try:
        from app.ml_model.model import AccidentRiskModel
        print("  ✓ app.ml_model.model imported")
    except Exception as e:
        print(f"  ✗ app.ml_model.model import failed: {e}")
        return False
    
    try:
        from app.models.database import DatabaseManager, PredictionRecord
        print("  ✓ app.models.database imported")
    except Exception as e:
        print(f"  ✗ app.models.database import failed: {e}")
        return False
    
    try:
        from app.services.prediction_service import PredictionService
        print("  ✓ app.services.prediction_service imported")
    except Exception as e:
        print(f"  ✗ app.services.prediction_service import failed: {e}")
        return False
    
    try:
        from app.utils.cache import CacheManager
        print("  ✓ app.utils.cache imported")
    except Exception as e:
        print(f"  ✗ app.utils.cache import failed: {e}")
        return False
    
    return True

def test_model_creation():
    """Test if ML model can be created"""
    print("\n✓ Testing ML model creation...")
    
    try:
        from app.ml_model.model import AccidentRiskModel
        model = AccidentRiskModel("test_model.joblib")
        
        # Generate data
        X, y = model.generate_synthetic_data(n_samples=100)
        print(f"  ✓ Generated {len(X)} synthetic samples")
        
        # Train model
        model.train()
        print(f"  ✓ Model trained successfully")
        
        # Test prediction with ALL 13 features (v2.1.0)
        test_input = {
            'traffic_density': 65,
            'weather': 'rain',
            'time_of_day': 'evening',
            'road_type': 'highway',
            'speed': 85,
            'driver_experience': 'intermediate',
            'vehicle_type': 'sedan',
            'visibility_distance': 400,
            'driver_alertness': 75,
            'location_zone_risk': 'medium',
            'road_condition': 'wet',
            'traffic_flow': 50,
            'speed_variance': 8
        }
        
        # Convert to DataFrame
        test_df = pd.DataFrame([test_input])
        risk_scores, feature_importance = model.predict(test_df)
        
        risk_score = risk_scores[0]
        if 0 <= risk_score <= 100:
            print(f"  ✓ Prediction working: risk_score = {risk_score:.1f}")
        else:
            print(f"  ✗ Invalid prediction value: {risk_score}")
            return False
        
        return True
    except Exception as e:
        print(f"  ✗ Model test failed: {e}")
        return False

def main():
    """Run all checks"""
    print("=" * 60)
    print("BACKEND VERIFICATION SCRIPT")
    print("=" * 60)
    
    checks = [
        ("Python Version", check_python_version),
        ("Dependencies", check_dependencies),
        ("Directory Structure", check_directories),
        ("Required Files", check_files),
        ("Module Imports", check_imports),
        ("ML Model", test_model_creation),
    ]
    
    results = []
    for name, check_func in checks:
        try:
            result = check_func()
            results.append((name, result))
        except Exception as e:
            print(f"\n✗ {name} check failed with error: {e}")
            results.append((name, False))
    
    # Summary
    print("\n" + "=" * 60)
    print("SUMMARY")
    print("=" * 60)
    
    passed = sum(1 for _, result in results if result)
    total = len(results)
    
    for name, result in results:
        status = "✓ PASS" if result else "✗ FAIL"
        print(f"{status}: {name}")
    
    print(f"\nTotal: {passed}/{total} checks passed")
    
    if passed == total:
        print("\n✓ All checks passed! Backend is ready to run.")
        print("\nTo start the backend, run:")
        print("  python -m uvicorn app.main:app --reload")
        print("\nThen open: http://localhost:5000/api/docs")
        return 0
    else:
        print("\n✗ Some checks failed. Fix errors above and try again.")
        return 1

if __name__ == "__main__":
    sys.exit(main())
