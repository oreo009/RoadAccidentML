# QUICK START - Accident Risk Backend

## 🚀 Get Running in 2 Minutes

### 1. Prerequisites
- Python 3.9+ installed
- Terminal/Command Prompt

### 2. Install & Run
```bash
# Navigate to backend
cd backend

# Create virtual environment
python -m venv venv

# Activate (Windows)
venv\Scripts\activate
# OR Activate (Mac/Linux)
source venv/bin/activate

# Install dependencies
pip install -r requirements.txt

# Start server
uvicorn app.main:app --reload
```

### 3. Test It
- Open browser: **http://localhost:5000/api/docs**
- Try a prediction via Swagger UI
- Or use curl:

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

---

## 📁 What's Included

✅ **Complete FastAPI Backend**
- 10+ production-ready endpoints
- ML prediction model (RandomForest)
- Database with SQLAlchemy ORM
- Redis-compatible caching
- Structured logging

✅ **Machine Learning**
- Accident risk prediction
- Feature importance analysis
- Risk recommendations
- Batch predictions (up to 100 at once)

✅ **Analytics**
- Prediction history
- Trend analysis
- Weather impact correlation
- Real-time simulation

✅ **Comprehensive Documentation**
- README.md - API reference
- ML_MODEL.md - ML details
- SETUP.md - Installation guide
- DEPLOYMENT.md - Production guide

---

## 🔌 Key Endpoints

| Endpoint | Method | Purpose |
|----------|--------|---------|
| `/api/v1/predict` | POST | Single prediction |
| `/api/v1/predict/batch` | POST | Batch predictions |
| `/api/v1/live-data` | GET | Real-time simulation |
| `/api/v1/history` | GET | Prediction history |
| `/api/v1/insights` | GET | Analytics & trends |
| `/api/v1/health` | GET | System health |

---

## 📊 Sample Prediction

**Request:**
```json
{
  "traffic_density": 65,
  "weather": "rain",
  "time_of_day": "evening",
  "road_type": "highway",
  "speed": 85
}
```

**Response:**
```json
{
  "risk_score": 68,
  "risk_level": "High",
  "confidence": 87.5,
  "recommendations": [
    "Reduce speed by 20 km/h due to rain",
    "Maintain greater following distance in evening traffic"
  ],
  "feature_importance": {
    "weather": 28,
    "speed": 22,
    "traffic_density": 18,
    "time_of_day": 14,
    "road_type": 8
  }
}
```

---

## ⚙️ Configuration

### Environment Variables (Optional)
```bash
cp .env.example .env
# Edit .env for custom settings
```

### Database
- **Default**: SQLite (auto-created)
- **Production**: PostgreSQL, MySQL
- Auto-initializes on first run

### API Keys
- Optional authentication
- Configure in `.env`: `VALID_API_KEYS=sk_key1,sk_key2`

---

## 🧪 Verify Installation

```bash
python verify_setup.py
```

This checks:
- ✓ Python version
- ✓ Dependencies installed
- ✓ Files present
- ✓ Modules loadable
- ✓ ML model functional

---

## 📁 Project Structure

```
backend/
├── app/
│   ├── main.py              # FastAPI app
│   ├── ml_model/            # ML model
│   ├── models/              # Database
│   ├── routes/              # API endpoints
│   ├── services/            # Business logic
│   ├── utils/               # Caching, logging
│   └── schemas.py           # Validation
├── requirements.txt         # Dependencies
├── README.md               # Full API docs
├── SETUP.md                # Installation guide
├── DEPLOYMENT.md           # Production guide
└── ML_MODEL.md             # ML documentation
```

---

## 🔧 Common Tasks

### Change Port
```bash
uvicorn app.main:app --reload --port 5001
```

### Production Mode (No Reload)
```bash
uvicorn app.main:app --host 0.0.0.0 --port 5000
```

### Use Gunicorn (Production)
```bash
pip install gunicorn
gunicorn -w 4 -k uvicorn.workers.UvicornWorker app.main:app
```

### View Logs
```bash
tail -f logs/app.log
```

---

## 🐛 Troubleshooting

| Problem | Solution |
|---------|----------|
| "Module not found" | Run `pip install -r requirements.txt` |
| Port 5000 in use | Use `--port 5001` |
| Database error | Auto-created, check logs/app.log |
| ML model error | Auto-trained on startup, wait ~10s |

---

## 📚 Full Documentation

- **API Endpoints**: See [README.md](README.md)
- **ML Model**: See [ML_MODEL.md](ML_MODEL.md)
- **Installation**: See [SETUP.md](SETUP.md)
- **Production**: See [DEPLOYMENT.md](DEPLOYMENT.md)

---

## 🎯 Next Steps

1. ✅ Install & run (see above)
2. 📖 Read [README.md](README.md) for API details
3. 🧠 Check [ML_MODEL.md](ML_MODEL.md) for prediction logic
4. 🚀 Deploy to production (see [DEPLOYMENT.md](DEPLOYMENT.md))
5. 🔗 Connect frontend at `http://localhost:5173`

---

## 📝 API Examples

### Python
```python
import requests

# Single prediction
response = requests.post(
    'http://localhost:5000/api/v1/predict',
    json={
        'traffic_density': 65,
        'weather': 'rain',
        'time_of_day': 'evening',
        'road_type': 'highway',
        'speed': 85
    }
)
print(response.json())
```

### JavaScript
```javascript
const response = await fetch('http://localhost:5000/api/v1/predict', {
  method: 'POST',
  headers: { 'Content-Type': 'application/json' },
  body: JSON.stringify({
    traffic_density: 65,
    weather: 'rain',
    time_of_day: 'evening',
    road_type: 'highway',
    speed: 85
  })
});
const data = await response.json();
console.log(data);
```

### cURL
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

---

## ✨ Features

- ⚡ FastAPI with async support
- 🤖 ML predictions with explanations
- 💾 SQLAlchemy database support
- 🔒 API key authentication
- ⚙️ Caching with Redis fallback
- 📊 Analytics and trends
- 🧪 Batch predictions
- 📝 Automatic Swagger docs
- 🔄 Real-time simulation
- 📋 Structured logging

---

## 🆘 Need Help?

1. Check logs: `tail -f logs/app.log`
2. Test health: `curl http://localhost:5000/api/v1/health`
3. Read docs at: `http://localhost:5000/api/docs`
4. See [README.md](README.md) for full API reference

---

**Version**: 1.0.0  
**Status**: ✅ Production Ready  
**Updated**: 2024-01-15

For full documentation, see:
- [README.md](README.md) - Complete API and setup
- [ML_MODEL.md](ML_MODEL.md) - Model details and features
- [SETUP.md](SETUP.md) - Detailed installation
- [DEPLOYMENT.md](DEPLOYMENT.md) - Production deployment
