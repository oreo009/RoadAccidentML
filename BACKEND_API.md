# Backend API Documentation

This document outlines the API requirements for the AI Accident Risk Prediction System backend.

## Base URL
```
http://localhost:5000
```

## Endpoints

### 1. POST /predict
Predicts the accident risk score based on current traffic and road conditions.

#### Request
```json
{
  "trafficLevel": 5,
  "weather": "clear",
  "timeOfDay": "day",
  "roadType": "highway",
  "speed": 60
}
```

**Parameters:**
- `trafficLevel` (integer, 0-10): Traffic density level
  - 0: No traffic
  - 10: Severe traffic jam

- `weather` (string, enum): Current weather condition
  - `"clear"`: Clear sky
  - `"cloudy"`: Cloudy
  - `"rainy"`: Rainy
  - `"snowy"`: Snowy
  - `"foggy"`: Foggy

- `timeOfDay` (string, enum): Time of day
  - `"morning"`: 6 AM - 12 PM
  - `"day"`: 12 PM - 6 PM
  - `"evening"`: 6 PM - 9 PM
  - `"night"`: 9 PM - 6 AM

- `roadType` (string, enum): Type of road
  - `"highway"`: Highway/Motorway
  - `"urban"`: Urban/City street
  - `"rural"`: Rural road
  - `"residential"`: Residential area

- `speed` (integer, 0-150): Vehicle speed in km/h

#### Response
```json
{
  "riskScore": 42,
  "trafficImpact": 50,
  "weatherImpact": 10,
  "speedImpact": 20,
  "timeImpact": 15
}
```

**Response Fields:**
- `riskScore` (integer, 0-100): Overall accident risk score
  - 0-33: Low risk
  - 34-66: Medium risk
  - 67-100: High risk

- `trafficImpact` (integer): Traffic contribution to risk (0-100%)
- `weatherImpact` (integer): Weather contribution to risk (0-100%)
- `speedImpact` (integer): Speed contribution to risk (0-100%)
- `timeImpact` (integer): Time of day contribution to risk (0-100%)

#### Status Codes
- **200 OK**: Prediction successful
- **400 Bad Request**: Invalid input parameters
- **500 Internal Server Error**: Server error

#### Error Response
```json
{
  "error": "Invalid traffic level",
  "details": "trafficLevel must be between 0 and 10"
}
```

## CORS Configuration
The backend must allow CORS requests from the frontend (http://localhost:5173):

```javascript
app.use(cors({
  origin: 'http://localhost:5173',
  credentials: true
}));
```

## Example cURL Request
```bash
curl -X POST http://localhost:5000/predict \
  -H "Content-Type: application/json" \
  -d '{
    "trafficLevel": 5,
    "weather": "rainy",
    "timeOfDay": "evening",
    "roadType": "urban",
    "speed": 45
  }'
```

## Example Implementation (Node.js/Express)
```javascript
const express = require('express');
const cors = require('cors');
const app = express();

app.use(cors());
app.use(express.json());

app.post('/predict', (req, res) => {
  const { trafficLevel, weather, timeOfDay, roadType, speed } = req.body;

  // Validate input
  if (trafficLevel < 0 || trafficLevel > 10) {
    return res.status(400).json({ error: 'Invalid traffic level' });
  }

  // Calculate risk score using your ML model
  const riskScore = calculateRiskScore({
    trafficLevel,
    weather,
    timeOfDay,
    roadType,
    speed
  });

  res.json({
    riskScore: Math.round(riskScore),
    trafficImpact: trafficLevel * 10,
    weatherImpact: getWeatherImpact(weather),
    speedImpact: Math.round((speed / 150) * 100),
    timeImpact: getTimeImpact(timeOfDay)
  });
});

app.listen(5000, () => {
  console.log('Server running on port 5000');
});
```

## Integration with Frontend

The frontend (React app) will make requests to this endpoint after the user fills the prediction form. The response will update the dashboard in real-time.

### Frontend Integration Code
```javascript
import axios from 'axios';

const handlePredict = async (formData) => {
  try {
    const response = await axios.post('http://localhost:5000/predict', {
      trafficLevel: formData.trafficLevel,
      weather: formData.weather,
      timeOfDay: formData.timeOfDay,
      roadType: formData.roadType,
      speed: formData.speed
    });
    
    const prediction = response.data;
    setResult(prediction);
  } catch (error) {
    console.error('Prediction error:', error);
  }
};
```

## Testing
Test the API using Postman, Insomnia, or similar tools before deploying to production.

### Test Cases
1. **Normal Case**: All parameters valid
2. **Edge Case**: Maximum values
3. **Edge Case**: Minimum values
4. **Error Case**: Missing required field
5. **Error Case**: Invalid enum value

## Performance Considerations
- Response time should be < 100ms
- Support concurrent requests (at least 100 RPS)
- Implement rate limiting if needed
- Cache results for frequently used condition combinations

## Security
- Validate all input parameters
- Implement rate limiting
- Use HTTPS in production
- Add authentication if needed
- Sanitize error messages
