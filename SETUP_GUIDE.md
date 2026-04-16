# 🚗 AI Accident Risk Prediction System - Complete Setup Guide

A modern, production-ready AI-powered accident risk prediction system with React frontend and Flask/Node.js backend.

## 📋 Table of Contents
1. [Project Overview](#project-overview)
2. [Tech Stack](#tech-stack)
3. [Quick Start](#quick-start)
4. [Project Structure](#project-structure)
5. [Frontend Setup](#frontend-setup)
6. [Backend Setup](#backend-setup)
7. [Running the Application](#running-the-application)
8. [API Documentation](#api-documentation)
9. [Deployment](#deployment)
10. [Troubleshooting](#troubleshooting)

## 🎯 Project Overview

This is a complete accident risk prediction system that uses AI/ML to analyze real-time traffic conditions and predict accident probabilities. The system features:

- **Real-time Risk Prediction**: AI model analyzes traffic, weather, speed, and time factors
- **Interactive Dashboard**: Beautiful UI with live metrics and visualizations
- **Responsive Design**: Works seamlessly on desktop, tablet, and mobile
- **Production-Ready**: Built with modern best practices and optimization

## 🛠️ Tech Stack

### Frontend
- **React 19** - Latest React with hooks
- **Vite** - Ultra-fast build tool
- **Tailwind CSS** - Utility-first CSS framework
- **Framer Motion** - Smooth animations
- **Recharts** - Data visualization
- **Axios** - HTTP client
- **Lucide Icons** - Beautiful icon library
- **React Hot Toast** - Notifications

### Backend (recommended)
- **Node.js** (Express) or **Python** (Flask/FastAPI)
- **Scikit-learn** / **TensorFlow** (for ML model)
- **Pandas** (data processing)
- **NumPy** (numerical computation)

## 🚀 Quick Start

### Prerequisites
- Node.js 16+ and npm
- Python 3.8+ (for backend)
- Git

### 1. Clone and Navigate
```bash
cd accident-risk-ai
```

### 2. Frontend Setup
```bash
cd frontend/vite-project
npm install --legacy-peer-deps
npm run dev
```
Frontend will be available at `http://localhost:5173`

### 3. Backend Setup (Node.js example)
```bash
cd backend
npm install
npm start
```
Backend will be available at `http://localhost:5000`

### 4. Open Browser
Visit `http://localhost:5173` to see the application.

## 📂 Project Structure

```
accident-risk-ai/
├── frontend/
│   └── vite-project/
│       ├── src/
│       │   ├── components/        # Reusable React components
│       │   │   ├── Navbar.jsx
│       │   │   ├── Hero.jsx
│       │   │   ├── InputPanel.jsx
│       │   │   ├── ResultPanel.jsx
│       │   │   ├── RiskIndicator.jsx
│       │   │   ├── DashboardCards.jsx
│       │   │   └── Footer.jsx
│       │   ├── pages/            # Full page components
│       │   │   └── DashboardPage.jsx
│       │   ├── App.jsx           # Root component
│       │   ├── main.jsx          # Entry point
│       │   └── index.css         # Global styles
│       ├── public/               # Static assets
│       ├── package.json
│       ├── vite.config.js
│       ├── tailwind.config.js
│       └── README-FRONTEND.md
├── backend/
│   ├── server.js               # Express server
│   ├── routes/
│   ├── models/                 # ML models
│   └── package.json
├── dataset/                     # Training data
├── ai-service/                  # AI model service
├── BACKEND_API.md              # API documentation
└── README.md                   # Main README
```

## 🎨 Frontend Setup

### Installation
```bash
cd frontend/vite-project
npm install --legacy-peer-deps
```

### Development
```bash
npm run dev    # Start dev server at localhost:5173
npm run build  # Build for production
npm run lint   # Run ESLint
```

### Key Components

**Navbar.jsx** - Navigation bar with responsive menu
**Hero.jsx** - Landing page with particle animation
**InputPanel.jsx** - Form for prediction input
**ResultPanel.jsx** - Risk score display with recommendations
**RiskIndicator.jsx** - Speedometer-style risk gauge
**DashboardCards.jsx** - Live metrics and charts
**DashboardPage.jsx** - Main dashboard layout

### Styling
- **Dark Theme**: Black background with blue/purple accents
- **Glassmorphism**: Semi-transparent cards with blur effects
- **Responsive**: Mobile-first design with breakpoints
- **Animations**: Framer Motion for smooth transitions

## 🔧 Backend Setup

### Node.js/Express Setup (Recommended)
```bash
cd backend
npm install
npm start
```

### Basic Server Template
```javascript
const express = require('express');
const cors = require('cors');
const axios = require('axios');

const app = express();
app.use(cors());
app.use(express.json());

app.post('/predict', async (req, res) => {
  const { trafficLevel, weather, timeOfDay, roadType, speed } = req.body;
  
  // Validate inputs
  if (!trafficLevel || trafficLevel < 0 || trafficLevel > 10) {
    return res.status(400).json({ error: 'Invalid traffic level' });
  }

  try {
    // Call your ML model or AI service
    const prediction = await predictRisk({
      trafficLevel,
      weather,
      timeOfDay,
      roadType,
      speed
    });

    res.json({
      riskScore: prediction.riskScore,
      trafficImpact: prediction.trafficImpact,
      weatherImpact: prediction.weatherImpact,
      speedImpact: prediction.speedImpact,
      timeImpact: prediction.timeImpact
    });
  } catch (error) {
    res.status(500).json({ error: 'Prediction failed' });
  }
});

app.listen(5000, () => {
  console.log('Server running on port 5000');
});
```

### Python/Flask Setup (Alternative)
```bash
pip install flask flask-cors numpy pandas scikit-learn

# Create app.py
from flask import Flask, request, jsonify
from flask_cors import CORS
import numpy as np

app = Flask(__name__)
CORS(app)

@app.route('/predict', methods=['POST'])
def predict():
    data = request.json
    # Your ML model prediction logic
    risk_score = calculate_risk(data)
    
    return jsonify({
        'riskScore': risk_score,
        'trafficImpact': data['trafficLevel'] * 10,
        'weatherImpact': get_weather_impact(data['weather']),
        'speedImpact': (data['speed'] / 150) * 100,
        'timeImpact': get_time_impact(data['timeOfDay'])
    })

if __name__ == '__main__':
    app.run(port=5000)
```

## 🎬 Running the Application

### Terminal 1: Start Frontend
```bash
cd frontend/vite-project
npm run dev
# Output: ➜  Local:   http://localhost:5173
```

### Terminal 2: Start Backend
```bash
cd backend
npm start
# Output: Server running on port 5000
```

### Access Application
- **Frontend**: http://localhost:5173
- **API**: http://localhost:5000/predict

## 📊 API Documentation

### POST /predict

**Request:**
```json
{
  "trafficLevel": 5,      // 0-10
  "weather": "clear",      // clear, cloudy, rainy, snowy, foggy
  "timeOfDay": "day",      // morning, day, evening, night
  "roadType": "highway",   // highway, urban, rural, residential
  "speed": 60              // 0-150 km/h
}
```

**Response:**
```json
{
  "riskScore": 42,
  "trafficImpact": 50,
  "weatherImpact": 10,
  "speedImpact": 20,
  "timeImpact": 15
}
```

### Risk Score Levels
- **0-33**: ✅ Low Risk (Safe to drive)
- **34-66**: ⚠️ Medium Risk (Exercise caution)
- **67-100**: 🚨 High Risk (Avoid this route)

For complete API documentation, see [BACKEND_API.md](./BACKEND_API.md)

## 🌐 Deployment

### Frontend Deployment (Vercel/Netlify)

#### Vercel
```bash
npm i -g vercel
cd frontend/vite-project
vercel
# Follow prompts to deploy
```

#### Netlify
```bash
npm i -g netlify-cli
cd frontend/vite-project
npm run build
netlify deploy --prod --dir=dist
```

### Backend Deployment (Heroku/Railway/Render)

#### Heroku
```bash
heroku login
heroku create accident-risk-api
git push heroku main
```

#### Environment Variables
```
# .env
PORT=5000
NODE_ENV=production
DATABASE_URL=your_database_url
MODEL_PATH=./models/risk_model.pkl
```

### Docker Deployment

**Frontend Dockerfile:**
```dockerfile
FROM node:18-alpine
WORKDIR /app
COPY package*.json ./
RUN npm install --legacy-peer-deps
COPY . .
RUN npm run build
EXPOSE 3000
CMD ["npm", "run", "preview"]
```

**Backend Dockerfile:**
```dockerfile
FROM node:18-alpine
WORKDIR /app
COPY package*.json ./
RUN npm install
COPY . .
EXPOSE 5000
CMD ["npm", "start"]
```

**docker-compose.yml:**
```yaml
version: '3.8'
services:
  frontend:
    build: ./frontend/vite-project
    ports:
      - "3000:3000"
    environment:
      - VITE_API_URL=http://backend:5000
  
  backend:
    build: ./backend
    ports:
      - "5000:5000"
    environment:
      - NODE_ENV=production
```

Run with:
```bash
docker-compose up --build
```

## 🐛 Troubleshooting

### Frontend Issues

**Port Already in Use**
```bash
# Windows
netstat -ano | findstr :5173
taskkill /PID <PID> /F

# Mac/Linux
lsof -i :5173
kill -9 <PID>
```

**Dependencies Conflict**
```bash
rm -rf node_modules package-lock.json
npm install --legacy-peer-deps
```

**Build Errors**
```bash
npm run lint
npm run build -- --debug
```

### Backend Issues

**CORS Errors**
```javascript
// Ensure backend has CORS enabled
app.use(cors({
  origin: 'http://localhost:5173',
  methods: ['GET', 'POST'],
  credentials: true
}));
```

**Connection Refused**
```bash
# Verify backend is running
curl http://localhost:5000/predict

# Check if port is available
netstat -ano | findstr :5000
```

### Network Issues

**Frontend Can't Connect to Backend**
```javascript
// In DashboardPage.jsx, ensure correct API URL
const API_URL = 'http://localhost:5000';

// For production
const API_URL = process.env.VITE_API_URL;
```

**CORS Policy Error**
```javascript
// Backend must allow frontend origin
app.use(cors({
  origin: ['http://localhost:5173', 'https://yourdomain.com']
}));
```

## 📚 Additional Resources

- [React Documentation](https://react.dev)
- [Vite Documentation](https://vitejs.dev)
- [Tailwind CSS](https://tailwindcss.com)
- [Framer Motion](https://www.framer.com/motion)
- [Recharts](https://recharts.org)
- [Express.js](https://expressjs.com)
- [Flask](https://flask.palletsprojects.com)

## 🔒 Security Checklist

- [ ] Validate all user inputs on backend
- [ ] Implement rate limiting
- [ ] Use HTTPS in production
- [ ] Sanitize error messages
- [ ] Add authentication/authorization
- [ ] Implement CORS properly
- [ ] Use environment variables for secrets
- [ ] Keep dependencies updated
- [ ] Enable CSRF protection
- [ ] Add content security headers

## 📈 Performance Optimization

- Frontend: Lazy loading, code splitting, image optimization
- Backend: Caching, database indexing, query optimization
- API: Response compression, pagination, rate limiting

## 🤝 Contributing

1. Fork the repository
2. Create a feature branch
3. Make your changes
4. Submit a pull request

## 📄 License

This project is provided as-is for educational and commercial purposes.

## 👨‍💻 Support

For issues, feature requests, or questions, please refer to the README files in each module:
- Frontend: `frontend/vite-project/README-FRONTEND.md`
- Backend: `backend/README.md`
- API: `BACKEND_API.md`

---

**Ready to deploy? Start with the Quick Start section above! 🚀**
