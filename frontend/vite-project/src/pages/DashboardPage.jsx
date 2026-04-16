import { useState, useEffect } from "react";
import { useNavigate } from "react-router-dom";
import { motion } from "framer-motion";
import toast from "react-hot-toast";
import axios from "axios";
import InputPanel from "../components/InputPanel";
import ResultPanel from "../components/ResultPanel";
import DashboardCards from "../components/DashboardCards";
import Footer from "../components/Footer";
import { isAuthenticated } from "../utils/auth.js";
import { getTheme } from "../utils/theme.js";

export default function DashboardPage() {
  const [result, setResult] = useState(null);
  const [isLoading, setIsLoading] = useState(false);
  const navigate = useNavigate();
  const [currentTheme] = useState(getTheme());
  const [autoSpeedReduction, setAutoSpeedReduction] = useState(false);
  const [currentSpeed, setCurrentSpeed] = useState(null);

  const stopAutoSpeedReduction = () => {
    setAutoSpeedReduction(false);
    setCurrentSpeed(null);
  };

  useEffect(() => {
    if (!isAuthenticated()) {
      navigate("/login", { replace: true });
    }
  }, [navigate]);

  const startAutoSpeedReduction = async (originalFormData, currentResult) => {
    let speed = originalFormData.speed;
    const targetRisk = 35 + Math.random() * 5;

    while (speed > 20 && currentResult.riskScore > targetRisk) {
      await new Promise((resolve) => setTimeout(resolve, 1000));

      speed = Math.max(speed - 5, 20);
      setCurrentSpeed(speed);

      try {
        const apiData = {
          traffic_density: originalFormData.trafficLevel * 10,
          weather: originalFormData.weather,
          time_of_day: originalFormData.timeOfDay,
          road_type: originalFormData.roadType,
          speed,
        };

        const response = await axios.post("http://localhost:5000/api/v1/predict", apiData);
        const newPrediction = response.data;

        const newResult = {
          ...currentResult,
          riskScore: newPrediction.risk_score,
          riskLevel: newPrediction.risk_level,
          speedImpact: (speed / 150) * 100,
        };

        setResult(newResult);
        currentResult = newResult;

        if (newPrediction.risk_score <= targetRisk) {
          toast.success(`Vehicle slowed to ${speed} km/h and reached a safer risk band.`, {
            position: "bottom-right",
            duration: 3000,
          });
          break;
        }
      } catch (error) {
        console.error("Auto speed reduction error:", error);
        break;
      }
    }

    setAutoSpeedReduction(false);
  };

  const handlePredict = async (formData) => {
    setIsLoading(true);

    try {
      const apiData = {
        traffic_density: formData.trafficLevel * 10,
        weather: formData.weather,
        time_of_day: formData.timeOfDay,
        road_type: formData.roadType,
        speed: formData.speed,
      };

      const response = await axios.post("http://localhost:5000/api/v1/predict", apiData);

      await new Promise((resolve) => setTimeout(resolve, 500));

      const prediction = response.data;

      const finalResult = {
        riskScore: prediction.risk_score,
        riskLevel: prediction.risk_level,
        confidence: prediction.confidence,
        recommendations: prediction.recommendations,
        featureImportance: prediction.feature_importance,
        trafficImpact: prediction.feature_importance?.traffic_density || formData.trafficLevel * 10,
        weatherImpact: prediction.feature_importance?.weather || getWeatherImpact(formData.weather),
        speedImpact: prediction.feature_importance?.speed || (formData.speed / 150) * 100,
        timeImpact: prediction.feature_importance?.time_of_day || getTimeImpact(formData.timeOfDay),
      };

      setResult(finalResult);

      if (prediction.risk_score > 50) {
        setAutoSpeedReduction(true);
        setCurrentSpeed(formData.speed);
        startAutoSpeedReduction(formData, finalResult);
      } else {
        setAutoSpeedReduction(false);
        setCurrentSpeed(null);
      }

      if (prediction.risk_score >= 66) {
        toast.error("High risk detected. Consider an alternate route.", {
          position: "bottom-right",
          duration: 4000,
        });
      } else if (prediction.risk_score >= 33) {
        toast("Moderate risk detected. Drive with caution and stay alert.", {
          position: "bottom-right",
          duration: 4000,
        });
      } else {
        toast.success("Conditions look favorable for a safer trip.", {
          position: "bottom-right",
          duration: 4000,
        });
      }
    } catch (error) {
      console.error("Prediction error:", error);

      if (error.code === "ERR_NETWORK" || !error.response) {
        toast.error("Backend server not available. Showing demo-mode predictions.", {
          position: "bottom-right",
          duration: 3000,
        });

        setResult({
          riskScore: calculateRiskScore(formData),
          trafficImpact: formData.trafficLevel * 10,
          weatherImpact: getWeatherImpact(formData.weather),
          speedImpact: (formData.speed / 150) * 100,
          timeImpact: getTimeImpact(formData.timeOfDay),
        });
      } else {
        toast.error("Failed to get prediction. Please try again.", {
          position: "bottom-right",
        });
      }
    } finally {
      setIsLoading(false);
    }
  };

  return (
    <section id="dashboard">
      <motion.div
        initial={{ opacity: 0 }}
        animate={{ opacity: 1 }}
        transition={{ duration: 0.6 }}
        className="min-h-screen py-8"
      >
        <div className="container mx-auto max-w-7xl px-4">
          <motion.div
            initial={{ opacity: 0, y: -20 }}
            animate={{ opacity: 1, y: 0 }}
            transition={{ delay: 0.1 }}
            className="mb-12"
          >
            <h1 className="mb-2 break-words text-3xl font-bold leading-tight text-white sm:text-4xl md:text-5xl">
              Risk Prediction Dashboard
            </h1>
            <p className="text-sm text-white/60 md:text-base">
              Enter current conditions to get a real-time accident risk assessment.
            </p>
          </motion.div>

          <motion.section
            initial={{ opacity: 0, y: 20 }}
            animate={{ opacity: 1, y: 0 }}
            transition={{ delay: 0.2 }}
            className="mb-12"
          >
            <h2 className="mb-6 text-2xl font-bold text-white">Live Metrics</h2>
            <DashboardCards />
          </motion.section>

          <motion.section
            initial={{ opacity: 0, y: 20 }}
            animate={{ opacity: 1, y: 0 }}
            transition={{ delay: 0.3 }}
            className="mb-12"
          >
            <h2 className="mb-6 text-2xl font-bold text-white">Make a Prediction</h2>
            <div className="grid grid-cols-1 items-start gap-8 lg:grid-cols-2">
              <InputPanel onPredict={handlePredict} isLoading={isLoading} theme={currentTheme} />
              <ResultPanel
                result={result}
                loading={isLoading}
                autoSpeedReduction={autoSpeedReduction}
                currentSpeed={currentSpeed}
                onStopOverride={stopAutoSpeedReduction}
              />
            </div>
          </motion.section>

          <motion.section
            initial={{ opacity: 0, y: 20 }}
            animate={{ opacity: 1, y: 0 }}
            transition={{ delay: 0.4 }}
            className="mb-12"
          >
            <h2 className="mb-6 text-2xl font-bold text-white">How It Works</h2>
            <div className="grid grid-cols-1 gap-6 md:grid-cols-3">
              <InfoCard
                icon="AI"
                title="AI Analysis"
                description="The backend model evaluates live traffic, weather, time, and road conditions to estimate risk."
              />
              <InfoCard
                icon="Data"
                title="Data Processing"
                description="Predictions are informed by a model trained on millions of accident records and transformed feature patterns."
              />
              <InfoCard
                icon="Fast"
                title="Instant Prediction"
                description="Users get a response in seconds, along with risk level, confidence, and practical recommendations."
              />
            </div>
          </motion.section>
        </div>

        <Footer />
      </motion.div>
    </section>
  );
}

function InfoCard({ icon, title, description }) {
  return (
    <motion.div
      whileHover={{ y: -10 }}
      className="rounded-xl border border-white/10 bg-gradient-to-br from-blue-500/10 to-purple-500/10 p-6 backdrop-blur-md transition hover:border-blue-500/30"
    >
      <div className="mb-4 text-2xl font-semibold text-blue-300">{icon}</div>
      <h3 className="mb-2 text-lg font-bold text-white">{title}</h3>
      <p className="text-sm leading-relaxed text-white/60">{description}</p>
    </motion.div>
  );
}

function calculateRiskScore(formData) {
  let score = 0;

  score += formData.trafficLevel * 3.5;

  const weatherScores = {
    clear: 0,
    cloudy: 5,
    rain: 20,
    snow: 25,
    fog: 22,
  };
  score += weatherScores[formData.weather];

  const speedFactor = formData.speed > 80 ? (formData.speed - 80) * 0.15 : 0;
  score += speedFactor;

  const timeScores = {
    morning: 8,
    afternoon: 5,
    evening: 10,
    night: 15,
  };
  score += timeScores[formData.timeOfDay];

  const roadScores = {
    highway: 3,
    city: 5,
    rural: 2,
    urban: 4,
  };
  score += roadScores[formData.roadType];

  return Math.min(Math.round(score), 100);
}

function getWeatherImpact(weather) {
  const impacts = {
    clear: 10,
    cloudy: 20,
    rain: 60,
    snow: 75,
    fog: 65,
  };
  return impacts[weather];
}

function getTimeImpact(timeOfDay) {
  const impacts = {
    morning: 25,
    afternoon: 15,
    evening: 35,
    night: 50,
  };
  return impacts[timeOfDay];
}
