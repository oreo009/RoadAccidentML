# Backend Setup & Deployment Guide

## Quick Start (5 minutes)

### Prerequisites
- Python 3.9 or higher
- Pip package manager
- Git (for version control)

### Step 1: Navigate to Backend Directory
```bash
cd backend
```

### Step 2: Create Virtual Environment
```bash
python -m venv venv
```

**Activate Virtual Environment:**

**Windows:**
```bash
venv\Scripts\activate
```

**macOS/Linux:**
```bash
source venv/bin/activate
```

### Step 3: Install Dependencies
```bash
pip install -r requirements.txt
```

**Expected Output:**
```
Successfully installed fastapi-0.104.1 uvicorn-0.24.0 sqlalchemy-2.0.23 ...
```

### Step 4: Run the Server
```bash
uvicorn app.main:app --reload --host 0.0.0.0 --port 5000
```

**Expected Output:**
```
INFO:     Uvicorn running on http://0.0.0.0:5000 (Press CTRL+C to quit)
INFO:     Uvicorn running on http://0.0.0.0:5000
INFO:     Application startup complete
```

### Step 5: Test the API
Open browser and navigate to:
- **Swagger Documentation**: http://localhost:5000/api/docs
- **API Root**: http://localhost:5000/

---

## Project Structure

```
backend/
├── app/                           # Main application package
│   ├── __init__.py               # Package initialization
│   ├── main.py                   # FastAPI app initialization (NEW)
│   ├── schemas.py                # Pydantic validation models
│   ├── security.py               # API key authentication
│   │
│   ├── ml_model/                 # Machine learning module
│   │   ├── __init__.py
│   │   └── model.py              # RandomForest model
│   │
│   ├── models/                   # Database models
│   │   ├── __init__.py
│   │   └── database.py           # SQLAlchemy ORM
│   │
│   ├── routes/                   # API endpoints
│   │   ├── __init__.py
│   │   ├── predictions.py        # /api/v1/predict, /api/v1/insights, etc.
│   │   └── health.py             # /api/v1/health, /api/v1/status
│   │
│   ├── services/                 # Business logic
│   │   ├── __init__.py
│   │   └── prediction_service.py # PredictionService, DataAnalysisService
│   │
│   └── utils/                    # Utilities
│       ├── __init__.py
│       ├── cache.py              # Caching mechanism
│       └── logging_config.py     # Logging setup
│
├── models/                        # Saved ML models
├── logs/                         # Application logs
├── data/                         # Data files
│
├── requirements.txt              # Python dependencies
├── .env.example                  # Environment template
├── .gitignore                    # Git exclusions
├── README.md                     # API documentation
├── ML_MODEL.md                   # ML model documentation
├── SETUP.md                      # This file
└── server.js                     # Legacy Node.js server (optional)
```

---

## File Descriptions

### Core Application Files

#### `app/main.py` (NEW)
- **Purpose**: Initialize FastAPI application
- **Contains**:
  - FastAPI app creation with title and documentation
  - CORS middleware for frontend integration
  - Request logging middleware with UUID tracking
  - Exception handlers for validation and general errors
  - Lifespan context manager for startup/shutdown
  - Global instance initialization (database, model, cache)
  - Route registration (predictions, health)
- **Entry Point**: `uvicorn app.main:app --reload`

#### `app/schemas.py` (240 lines)
- **Purpose**: Pydantic models for request/response validation
- **Key Classes**:
  - `PredictionRequest`: Single prediction input validation
  - `PredictionResponse`: Prediction output with risk score, level, recommendations
  - `BatchPredictionRequest/Response`: Batch operations
  - `LiveDataResponse`: Real-time simulation data
  - `InsightResponse`: Analytics and trends
  - Database models: `PredictionHistory`, `TrafficSimulation`

#### `app/security.py` (50 lines)
- **Purpose**: API authentication and key management
- **Features**:
  - `verify_api_key()`: Validate API keys
  - `generate_api_key()`: Create new API keys
  - `hash_api_key()`: SHA256 hashing for storage
  - `VALID_API_KEYS`: Dictionary of authorized keys

#### `app/ml_model/model.py` (420 lines)
- **Purpose**: Machine learning model training and prediction
- **Key Methods**:
  - `generate_synthetic_data()`: Create 2000 training samples
  - `train()`: Train RandomForest model with metrics
  - `predict()`: Risk prediction with feature importance
  - `encode_features()`: Categorical feature encoding
  - `save()/load()`: Model serialization with joblib
  - `explain_prediction()`: Generate safety recommendations

#### `app/models/database.py` (270 lines)
- **Purpose**: Database models and persistence layer
- **Key Classes**:
  - `PredictionRecord`: SQLAlchemy model for storing predictions
  - `TrafficSimulation`: Model for simulation data
  - `DatabaseManager`: CRUD operations
- **Methods**:
  - `init_db()`: Initialize database
  - `save_prediction()`: Store prediction
  - `get_predictions()`: Retrieve history
  - `get_prediction_stats()`: Aggregate statistics

#### `app/services/prediction_service.py` (265 lines)
- **Purpose**: Business logic for predictions and analytics
- **Key Classes**:
  - `PredictionService`: Handles single/batch predictions
  - `DataAnalysisService`: Analytics and trend calculation
- **Methods**:
  - `predict()`: Single prediction logic
  - `batch_predict()`: Multiple predictions
  - `get_insights()`: Analytics from database
  - `get_risk_trend()`: Hourly risk trends
  - `get_weather_impact()`: Weather-to-risk correlation

#### `app/routes/predictions.py` (380 lines)
- **Purpose**: REST API endpoints for predictions
- **Endpoints**:
  - `POST /api/v1/predict`: Single prediction
  - `POST /api/v1/predict/batch`: Batch predictions
  - `GET /api/v1/live-data`: Real-time simulation
  - `GET /api/v1/history`: Prediction history
  - `GET /api/v1/insights`: Analytics
  - `GET /api/v1/trends`: Risk trends
  - `GET /api/v1/weather-impact`: Weather analysis

#### `app/routes/health.py` (95 lines)
- **Purpose**: System health and monitoring
- **Endpoints**:
  - `GET /api/v1/health`: System status
  - `GET /api/v1/status`: Detailed status
  - `GET /api/v1/stats`: Prediction statistics

#### `app/utils/cache.py` (110 lines)
- **Purpose**: Caching layer with Redis fallback
- **Key Classes**:
  - `CacheManager`: In-memory TTL-based cache
  - `RedisCache`: Redis wrapper with fallback
- **Methods**:
  - `get()`: Retrieve cached value
  - `set()`: Store value with TTL
  - `get_or_compute()`: Lazy evaluation pattern

#### `app/utils/logging_config.py` (45 lines)
- **Purpose**: Structured logging configuration
- **Features**:
  - Rotating file handler (10MB max, 10 backups)
  - Console output with formatting
  - Function-level logging with file:line numbers

### Configuration Files

#### `requirements.txt`
Python package dependencies with versions:
```
fastapi==0.104.1
uvicorn==0.24.0
sqlalchemy==2.0.23
pandas==2.1.3
numpy==1.26.2
scikit-learn==1.3.2
pydantic==2.5.0
python-multipart==0.0.6
joblib==1.3.2
python-dotenv==1.0.0
redis==5.0.0
```

#### `.env.example`
Template for environment variables:
- Database configuration (SQLite, PostgreSQL, MySQL)
- Cache settings (Redis URL, TTL)
- Logging configuration
- API keys
- CORS origins
- Model path

#### `.gitignore`
Excludes from version control:
- Virtual environment (`venv/`)
- Python cache files (`__pycache__/`, `*.pyc`)
- Database files (`*.db`, `*.sqlite`)
- Environment files (`.env`)
- Logs directory
- IDE files (`.vscode/`, `.idea/`)

### Documentation Files

#### `README.md` (Comprehensive)
- Features and requirements
- Installation instructions
- Complete API endpoint documentation with examples
- Risk level determination rules
- Risk scoring formula
- ML model details
- Configuration guide
- Logging setup
- Error handling
- Performance optimization
- Testing examples
- Frontend integration
- Troubleshooting guide

#### `ML_MODEL.md` (Detailed)
- Model architecture and design
- Input features explanation
- Output classes and scoring
- Training data description
- Risk scoring formula details
- Feature importance analysis
- Model performance metrics
- Feature encoding reference
- Explainability and recommendations
- Monitoring and retraining strategies
- Integration with API

---

## Installation Steps Explained

### Step 1: Virtual Environment

**Why?** Virtual environments isolate project dependencies from system Python.

```bash
python -m venv venv
```

**Activate:**
- Windows: `venv\Scripts\activate`
- macOS/Linux: `source venv/bin/activate`

**Check:** Prompt should show `(venv)` prefix

### Step 2: Install Dependencies

**Command:**
```bash
pip install -r requirements.txt
```

**What it does:**
- Reads `requirements.txt` with all package names and versions
- Downloads packages from PyPI
- Installs dependencies recursively

**Expected time:** 2-3 minutes (slower on first install)

**Verification:**
```bash
pip list
```
Should show all 11 packages installed

### Step 3: Run Server

**Command:**
```bash
uvicorn app.main:app --reload --host 0.0.0.0 --port 5000
```

**Parameters:**
- `app.main:app`: Import path to FastAPI app
- `--reload`: Auto-restart on code changes (dev only)
- `--host 0.0.0.0`: Listen on all network interfaces
- `--port 5000`: Use port 5000

**Output indicates:**
1. Database initialization
2. ML model loading/training
3. Cache initialization
4. Server startup

---

## Verified File Checklist

✅ **Python Packages** (6 directories)
- `app/` - Main application
- `app/routes/` - API endpoints
- `app/models/` - Database layer
- `app/services/` - Business logic
- `app/utils/` - Utilities
- `app/ml_model/` - ML implementation

✅ **Python Modules** (15 files)
- `app/__init__.py` - App initialization
- `app/main.py` - FastAPI app (NEW)
- `app/schemas.py` - Pydantic models
- `app/security.py` - Authentication
- `app/routes/__init__.py`
- `app/routes/predictions.py` - Prediction endpoints
- `app/routes/health.py` - Health endpoints
- `app/models/__init__.py`
- `app/models/database.py` - Database layer
- `app/services/__init__.py`
- `app/services/prediction_service.py` - Business logic
- `app/utils/__init__.py`
- `app/utils/cache.py` - Caching
- `app/utils/logging_config.py` - Logging
- `app/ml_model/__init__.py`
- `app/ml_model/model.py` - ML model

✅ **Configuration Files** (3 files)
- `requirements.txt` - Dependencies
- `.env.example` - Environment template
- `.gitignore` - Git exclusions

✅ **Documentation** (3 files)
- `README.md` - API & setup guide
- `ML_MODEL.md` - ML documentation
- `SETUP.md` - This file

---

## Running the Backend

### Basic Start
```bash
cd backend
source venv/bin/activate  # or venv\Scripts\activate on Windows
uvicorn app.main:app --reload
```

### With Custom Port
```bash
uvicorn app.main:app --reload --port 5001
```

### Production (without reload)
```bash
uvicorn app.main:app --host 0.0.0.0 --port 5000
```

### Using Gunicorn (Production)
```bash
pip install gunicorn
gunicorn -w 4 -k uvicorn.workers.UvicornWorker app.main:app
```

---

## Testing the API

### Health Check
```bash
curl http://localhost:5000/api/v1/health
```

### Single Prediction
```bash
curl -X POST http://localhost:5000/api/v1/predict \
  -H "Content-Type: application/json" \
  -d '{
    "traffic_density": 65,
    "weather": "rain",
    "time_of_day": "evening",
    "road_type": "highway",
    "speed": 85
  }'
```

### Live Data
```bash
curl http://localhost:5000/api/v1/live-data
```

### Swagger UI
Open: http://localhost:5000/api/docs

---

## Environment Configuration

### Create `.env` File

```bash
cp .env.example .env
```

### Edit Configuration

```env
# Database (default SQLite)
DATABASE_URL=sqlite:///./accident_risk.db

# OR PostgreSQL
DATABASE_URL=postgresql://user:password@localhost:5432/accident_db

# Cache settings
CACHE_TTL_SECONDS=300
REDIS_URL=redis://localhost:6379/0

# Logging
LOG_LEVEL=INFO
LOG_FILE=logs/app.log

# API Keys (optional)
VALID_API_KEYS=sk_test_123456,sk_prod_abcdef
```

---

## Database Setup

### SQLite (Default)
- **File**: `accident_risk.db` (auto-created)
- **No setup needed**: Database auto-initializes on startup
- **Good for**: Development and testing

### PostgreSQL (Production)
1. Install PostgreSQL
2. Create database:
   ```sql
   CREATE DATABASE accident_risk;
   CREATE USER app_user WITH PASSWORD 'password';
   GRANT ALL ON accident_risk TO app_user;
   ```
3. Update `.env`:
   ```
   DATABASE_URL=postgresql://app_user:password@localhost:5432/accident_risk
   ```
4. Install driver:
   ```bash
   pip install psycopg2-binary
   ```

### MySQL (Alternative)
1. Install MySQL
2. Create database:
   ```sql
   CREATE DATABASE accident_risk;
   CREATE USER 'app_user'@'localhost' IDENTIFIED BY 'password';
   GRANT ALL ON accident_risk.* TO 'app_user'@'localhost';
   FLUSH PRIVILEGES;
   ```
3. Update `.env`:
   ```
   DATABASE_URL=mysql+pymysql://app_user:password@localhost:3306/accident_risk
   ```
4. Install driver:
   ```bash
   pip install pymysql
   ```

---

## Troubleshooting

### Issue: "No module named 'app'"
**Solution**: Ensure you're in `backend` directory and venv is activated
```bash
cd backend
source venv/bin/activate
```

### Issue: "Port 5000 already in use"
**Solution**: Use different port
```bash
uvicorn app.main:app --port 5001
```

### Issue: "ModuleNotFoundError: No module named 'fastapi'"
**Solution**: Install requirements
```bash
pip install -r requirements.txt
```

### Issue: Database connection error
**Solution**: Check DATABASE_URL in .env
```bash
sqlite:///./accident_risk.db  # Relative path
```

### Issue: "ML model not found"
**Solution**: Model auto-trains on startup. Check logs:
```bash
tail -f logs/app.log
```

---

## Integration with Frontend

The frontend (at `http://localhost:5173`) connects to backend at:
```
http://localhost:5000/api/v1
```

### CORS Configuration
Backend allows requests from frontend by default. Customize in `main.py`:
```python
app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:5173", "http://localhost:3000"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)
```

---

## Performance Tips

1. **Enable Redis**: Much faster caching
   ```bash
   pip install redis
   redis-server
   ```

2. **Use PostgreSQL**: Better for high volume
   ```bash
   pip install psycopg2-binary
   ```

3. **Run with Gunicorn**: Production-grade server
   ```bash
   gunicorn -w 4 -k uvicorn.workers.UvicornWorker app.main:app
   ```

4. **Enable Database Connection Pooling**: Configured automatically

---

## Monitoring

### Check Logs
```bash
tail -f logs/app.log
```

### Monitor Performance
```
GET /api/v1/stats
```

### Health Checks
```
GET /api/v1/health
```

---

## Deployment Checklist

- [ ] Python 3.9+ installed
- [ ] Dependencies installed: `pip install -r requirements.txt`
- [ ] Database configured (`.env` created)
- [ ] API keys configured (if needed)
- [ ] CORS origins configured for frontend
- [ ] Logs directory created
- [ ] Models directory created
- [ ] Redis configured (optional but recommended)
- [ ] Server started: `uvicorn app.main:app --reload`
- [ ] Health check passes: `GET /api/v1/health`
- [ ] Swagger docs accessible: `http://localhost:5000/api/docs`

---

## Additional Commands

### Check Python Version
```bash
python --version  # Should be 3.9+
```

### Verify Dependencies
```bash
pip list
```

### Update Dependencies
```bash
pip install -r requirements.txt --upgrade
```

### Export Dependencies
```bash
pip freeze > requirements.txt
```

### Deactivate Virtual Environment
```bash
deactivate
```

---

## Next Steps

1. ✅ Backend installed and running
2. 📝 Run tests: `pytest` (if tests are added)
3. 🚀 Deploy to production
4. 📊 Monitor performance with logs
5. 🔄 Integrate with frontend at `http://localhost:5173`

---

## Support

For issues:
1. Check `logs/app.log` for error details
2. Review API documentation at `http://localhost:5000/api/docs`
3. Check `README.md` for endpoint reference
4. See `ML_MODEL.md` for model details

---

**Last Updated**: 2024-01-15  
**Status**: Production Ready ✅
