const express = require("express");
const cors = require("cors");
const axios = require("axios");

const app = express();

// Middleware
app.use(cors({
    origin: ['http://localhost:5173', 'http://localhost:3000'],
    credentials: true,
    methods: ['GET', 'POST', 'OPTIONS'],
    allowedHeaders: ['Content-Type', 'Authorization']
}));
app.use(express.json());

// Health check
app.get("/", (req, res) => {
    res.json({
        status: "OK",
        message: "Backend is running 🚀",
        timestamp: new Date().toISOString()
    });
});

// Health check endpoint
app.get("/health", (req, res) => {
    res.json({
        status: "healthy",
        uptime: process.uptime(),
        timestamp: new Date().toISOString()
    });
});

// Prediction endpoint
app.post("/predict", async (req, res) => {
    try {
        const { trafficLevel, weather, timeOfDay, roadType, speed } = req.body;

        // Validate inputs
        if (trafficLevel === undefined || trafficLevel < 0 || trafficLevel > 10) {
            return res.status(400).json({
                error: "Invalid traffic level",
                details: "trafficLevel must be a number between 0 and 10"
            });
        }

        const validWeather = ['clear', 'cloudy', 'rainy', 'snowy', 'foggy'];
        if (!weather || !validWeather.includes(weather.toLowerCase())) {
            return res.status(400).json({
                error: "Invalid weather",
                details: `weather must be one of: ${validWeather.join(', ')}`
            });
        }

        const validTimes = ['morning', 'day', 'evening', 'night'];
        if (!timeOfDay || !validTimes.includes(timeOfDay.toLowerCase())) {
            return res.status(400).json({
                error: "Invalid time of day",
                details: `timeOfDay must be one of: ${validTimes.join(', ')}`
            });
        }

        const validRoads = ['highway', 'urban', 'rural', 'residential'];
        if (!roadType || !validRoads.includes(roadType.toLowerCase())) {
            return res.status(400).json({
                error: "Invalid road type",
                details: `roadType must be one of: ${validRoads.join(', ')}`
            });
        }

        if (speed === undefined || speed < 0 || speed > 150) {
            return res.status(400).json({
                error: "Invalid speed",
                details: "speed must be a number between 0 and 150 km/h"
            });
        }

        // Calculate risk score (mock implementation)
        const prediction = calculateRiskScore({
            trafficLevel,
            weather: weather.toLowerCase(),
            timeOfDay: timeOfDay.toLowerCase(),
            roadType: roadType.toLowerCase(),
            speed
        });

        // Try to call AI service if available
        try {
            const aiResponse = await axios.post("http://localhost:8000/predict", req.body, {
                timeout: 5000
            });
            return res.json(aiResponse.data);
        } catch (aiError) {
            // AI service not available, use calculated prediction
            console.log("AI service not available, using fallback calculation");
            res.json(prediction);
        }
    } catch (error) {
        console.error("Prediction error:", error);
        res.status(500).json({
            error: "Internal server error",
            message: "Failed to process prediction request"
        });
    }
});

// Statistics endpoint
app.get("/stats", (req, res) => {
    res.json({
        totalPredictions: 1000,
        avgRiskScore: 45.3,
        highRiskPercentage: 25,
        lowRiskPercentage: 50,
        mediumRiskPercentage: 25
    });
});

// Error handling middleware
app.use((err, req, res, next) => {
    console.error("Error:", err);
    res.status(500).json({
        error: "Internal server error",
        message: err.message
    });
});

// 404 handler
app.use((req, res) => {
    res.status(404).json({
        error: "Not found",
        message: "The requested endpoint does not exist"
    });
});

// Start server
const PORT = process.env.PORT || 5000;
app.listen(PORT, () => {
    console.log(`✅ Server running on http://localhost:${PORT}`);
    console.log(`📊 API Documentation: http://localhost:${PORT}/`);
});

// Risk calculation function
function calculateRiskScore(data) {
    let score = 0;

    // Traffic impact (0-35 points)
    score += data.trafficLevel * 3.5;

    // Weather impact (0-25 points)
    const weatherScores = {
        'clear': 0,
        'cloudy': 5,
        'rainy': 20,
        'snowy': 25,
        'foggy': 22
    };
    score += weatherScores[data.weather] || 0;

    // Speed impact (0-20 points)
    const speedFactor = data.speed > 80 ? (data.speed - 80) * 0.15 : 0;
    score += Math.min(speedFactor, 20);

    // Time impact (0-15 points)
    const timeScores = {
        'morning': 8,
        'day': 5,
        'evening': 10,
        'night': 15
    };
    score += timeScores[data.timeOfDay] || 0;

    // Road type impact (0-5 points)
    const roadScores = {
        'highway': 3,
        'urban': 5,
        'rural': 2,
        'residential': 3
    };
    score += roadScores[data.roadType] || 0;

    const riskScore = Math.min(Math.round(score), 100);

    // Calculate impact percentages
    const trafficImpact = Math.round((data.trafficLevel / 10) * 100);
    const weatherImpact = weatherScores[data.weather] || 0;
    const speedImpact = Math.round((Math.max(0, data.speed - 50) / 100) * 100);
    const timeImpact = ((timeScores[data.timeOfDay] || 0) / 15) * 100;

    return {
        riskScore,
        trafficImpact,
        weatherImpact,
        speedImpact: Math.round(speedImpact),
        timeImpact: Math.round(timeImpact),
        timestamp: new Date().toISOString(),
        riskLevel: riskScore < 33 ? 'Low' : riskScore < 66 ? 'Medium' : 'High'
    };
}