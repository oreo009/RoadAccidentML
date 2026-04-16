import { motion } from "framer-motion";
import { AlertCircle, CheckCircle, Shield, Lock } from "lucide-react";
import { useState } from "react";
import toast from "react-hot-toast";
import axios from "axios";
import RiskIndicator from "./RiskIndicator";
import { getUser } from "../utils/auth.js";

export default function ResultPanel({
  result,
  loading,
  autoSpeedReduction = false,
  currentSpeed = null,
  onStopOverride,
}) {
  const [showOverride, setShowOverride] = useState(false);
  const [overridePassword, setOverridePassword] = useState("");
  const [emergencyReason, setEmergencyReason] = useState("");
  const [overrideLoading, setOverrideLoading] = useState(false);
  const [overrideStatus, setOverrideStatus] = useState(null);

  const handleOverride = async () => {
    if (!overridePassword || !emergencyReason) {
      toast.error("Please fill in all fields");
      return;
    }

    setOverrideLoading(true);

    const user = getUser();
    if (!user || user.password !== overridePassword) {
      toast.error("Invalid password");
      setOverrideLoading(false);
      return;
    }

    try {
      const response = await axios.post("http://localhost:5000/api/v1/override/request", {
        user_email: user.email,
        user_name: user.name,
        emergency_reason: emergencyReason,
        risk_score: result?.riskScore || 0,
        risk_level: result?.riskLevel || "Unknown",
        password_verified: true,
      });

      const decision = response.data;
      setOverrideStatus(decision);

      if (!decision.approved) {
        toast.error(decision.message, {
          position: "top-center",
          duration: 5000,
        });
        return;
      }

      toast.success(decision.message, {
        position: "top-center",
        duration: 5000,
      });

      if (onStopOverride) {
        onStopOverride();
      }

      setShowOverride(false);
      setOverridePassword("");
      setEmergencyReason("");
    } catch (error) {
      const detail = error.response?.data?.detail || "Override request failed";
      toast.error(detail);
    } finally {
      setOverrideLoading(false);
    }
  };

  const handleResetRequest = async () => {
    const user = getUser();
    if (!user) {
      toast.error("User details missing. Please login again.");
      return;
    }
    if (!emergencyReason) {
      toast.error("Please select an emergency reason before requesting reset.");
      return;
    }

    setOverrideLoading(true);
    try {
      const response = await axios.post("http://localhost:5000/api/v1/override/request-reset", {
        user_email: user.email,
        reason: `Reset requested after override ban. Latest reason: ${emergencyReason}`,
      });
      setOverrideStatus(response.data);
      toast.success(response.data.message, {
        position: "top-center",
        duration: 5000,
      });
    } catch (error) {
      const detail = error.response?.data?.detail || "Reset request failed";
      toast.error(detail);
    } finally {
      setOverrideLoading(false);
    }
  };

  if (loading) {
    return (
      <motion.div
        initial={{ opacity: 0, x: 30 }}
        animate={{ opacity: 1, x: 0 }}
        transition={{ duration: 0.6 }}
        className="rounded-2xl border border-white/10 bg-gradient-to-br from-purple-500/10 to-pink-500/10 p-6 backdrop-blur-md md:p-8"
      >
        <div className="flex h-96 flex-col items-center justify-center">
          <motion.div
            animate={{ rotate: 360 }}
            transition={{ duration: 2, repeat: Infinity, ease: "linear" }}
            className="h-16 w-16 rounded-full border-4 border-purple-500 border-t-blue-500"
          />
          <p className="mt-4 text-lg text-white/60">Analyzing conditions...</p>
        </div>
      </motion.div>
    );
  }

  if (!result) {
    return (
      <motion.div
        initial={{ opacity: 0, x: 30 }}
        animate={{ opacity: 1, x: 0 }}
        transition={{ duration: 0.6 }}
        className="flex min-h-96 items-center justify-center rounded-2xl border border-white/10 bg-gradient-to-br from-purple-500/10 to-pink-500/10 p-6 backdrop-blur-md md:p-8"
      >
        <div className="text-center">
          <p className="text-lg text-white/60">
            Enter your details and click "Get Prediction" to analyze risk.
          </p>
        </div>
      </motion.div>
    );
  }

  const riskScore = result.riskScore || 0;
  const riskLevel = result.riskLevel || "Unknown";
  const confidence = result.confidence || 0;
  const recommendations = result.recommendations || [];

  return (
    <motion.div
      initial={{ opacity: 0, x: 30 }}
      animate={{ opacity: 1, x: 0 }}
      transition={{ duration: 0.6 }}
      className="min-w-0 overflow-hidden rounded-2xl border border-white/10 bg-gradient-to-br from-purple-500/10 to-pink-500/10 p-6 backdrop-blur-md md:p-8"
    >
      <div className="space-y-8">
        <div className="flex justify-center">
          <RiskIndicator riskScore={riskScore} />
        </div>

        {autoSpeedReduction && currentSpeed !== null && (
          <motion.div
            initial={{ opacity: 0, scale: 0.8 }}
            animate={{ opacity: 1, scale: 1 }}
            className="flex flex-col items-center rounded-2xl border border-blue-500/20 bg-gradient-to-br from-blue-500/10 to-cyan-500/10 p-6 backdrop-blur-md"
          >
            <h3 className="mb-4 flex items-center gap-2 text-center text-xl font-bold text-white">
              <motion.span
                animate={{ rotate: 360 }}
                transition={{ duration: 2, repeat: Infinity, ease: "linear" }}
              >
                *
              </motion.span>
              Auto Speed Reduction Active
            </h3>

            <div className="relative">
              <div className="flex h-32 w-32 items-center justify-center rounded-full border-4 border-blue-500/30 bg-gradient-to-br from-gray-800 to-gray-900">
                <div className="text-center">
                  <motion.div
                    key={currentSpeed}
                    initial={{ scale: 1.2, color: "#ef4444" }}
                    animate={{ scale: 1, color: "#ffffff" }}
                    className="text-3xl font-bold text-white"
                  >
                    {currentSpeed}
                  </motion.div>
                  <div className="text-xs text-white/60">km/h</div>
                </div>
              </div>

              <motion.div
                animate={{ x: [0, 10, 0], opacity: [1, 0.5, 1] }}
                transition={{ duration: 1, repeat: Infinity }}
                className="absolute -right-2 -top-2 rounded-full bg-red-500 px-2 py-1 text-xs font-semibold text-white"
              >
                Reducing
              </motion.div>
            </div>

            <p className="mt-4 text-center text-sm text-white/70">
              Vehicle is automatically slowing down to reach a safer operating range.
            </p>

            <motion.button
              whileHover={{ scale: 1.05 }}
              whileTap={{ scale: 0.95 }}
              onClick={() => setShowOverride(true)}
              className="mt-4 flex items-center gap-2 rounded-lg border border-red-500/50 bg-red-500/20 px-4 py-2 font-semibold text-red-200 transition hover:bg-red-500/30"
            >
              <Shield size={16} />
              Emergency Override
            </motion.button>
          </motion.div>
        )}

        <motion.div
          initial={{ opacity: 0, y: 10 }}
          animate={{ opacity: 1, y: 0 }}
          transition={{ delay: 0.2 }}
          className="text-center"
        >
          <h3 className="mb-2 text-xl font-bold text-white">Risk Assessment</h3>
          <p className="text-white/70">
            Risk Level: <span className="font-semibold text-white">{riskLevel}</span>
          </p>
          <p className="text-white/70">
            Confidence: <span className="font-semibold text-white">{confidence.toFixed(1)}%</span>
          </p>
        </motion.div>

        <motion.div
          initial={{ opacity: 0, y: 10 }}
          animate={{ opacity: 1, y: 0 }}
          transition={{ delay: 0.3 }}
        >
          <h3 className="mb-4 flex items-center gap-2 text-xl font-bold text-white">
            <AlertCircle size={24} className="text-blue-400" />
            AI Recommendations
          </h3>

          <div className="space-y-4 rounded-lg border border-white/10 bg-white/5 p-5">
            <motion.div
              whileHover={{ scale: 1.02 }}
              className={`rounded-lg border-l-4 p-4 ${
                riskScore < 35
                  ? "border-green-500 bg-green-500/10 text-green-200"
                  : riskScore < 70
                    ? "border-yellow-500 bg-yellow-500/10 text-yellow-200"
                    : "border-red-500 bg-red-500/10 text-red-200"
              }`}
            >
              <div className="flex items-start gap-3">
                {riskScore < 35 ? (
                  <CheckCircle size={24} className="mt-1 flex-shrink-0" />
                ) : (
                  <AlertCircle size={24} className="mt-1 flex-shrink-0" />
                )}
                <div className="min-w-0">
                  <p className="mb-1 font-semibold">
                    {riskScore < 35 && "Safe to Proceed"}
                    {riskScore >= 35 && riskScore < 70 && "Proceed with Caution"}
                    {riskScore >= 70 && "Avoid This Route"}
                  </p>
                  <p className="break-words text-sm leading-relaxed">
                    {recommendations.length > 0
                      ? recommendations.join(". ")
                      : riskScore < 35
                        ? "Current conditions are favorable for safe driving. Continue with normal precautions."
                        : riskScore < 70
                          ? "Moderate risk detected. Reduce speed, improve following distance, and stay alert."
                          : "High accident risk. Consider alternative routes or postpone your journey."}
                  </p>
                </div>
              </div>
            </motion.div>

            <div className="space-y-2 border-t border-white/10 pt-4">
              <h4 className="text-sm font-semibold text-white/80">Risk Factors:</h4>
              <div className="space-y-2">
                <RiskFactor
                  label="Traffic Density"
                  value={
                    result.featureImportance?.traffic_density
                      ? result.featureImportance.traffic_density * 100
                      : result.trafficImpact || 40
                  }
                />
                <RiskFactor
                  label="Weather"
                  value={
                    result.featureImportance?.weather
                      ? result.featureImportance.weather * 100
                      : result.weatherImpact || 30
                  }
                />
                <RiskFactor
                  label="Speed"
                  value={
                    result.featureImportance?.speed
                      ? result.featureImportance.speed * 100
                      : result.speedImpact || 20
                  }
                />
                <RiskFactor
                  label="Time of Day"
                  value={
                    result.featureImportance?.time_of_day
                      ? result.featureImportance.time_of_day * 100
                      : result.timeImpact || 10
                  }
                />
              </div>
            </div>
          </div>
        </motion.div>

        {riskScore >= 66 && (
          <motion.div
            initial={{ opacity: 0, y: -10 }}
            animate={{ opacity: 1, y: 0 }}
            className="relative overflow-hidden"
          >
            <div className="relative rounded-lg border-2 border-red-500/50 bg-red-500/20 p-4 backdrop-blur">
              <p className="flex items-center gap-2 font-semibold text-red-200">
                <motion.span
                  animate={{ scale: [1, 1.2, 1] }}
                  transition={{ duration: 0.8, repeat: Infinity }}
                >
                  !
                </motion.span>
                Critical alert: high accident risk detected in your current conditions.
              </p>
            </div>
          </motion.div>
        )}

        <p className="text-center text-xs text-white/40">
          Prediction generated at{" "}
          {new Date().toLocaleTimeString("en-US", {
            hour: "2-digit",
            minute: "2-digit",
            second: "2-digit",
          })}
        </p>
      </div>

      {showOverride && (
        <motion.div
          initial={{ opacity: 0 }}
          animate={{ opacity: 1 }}
          exit={{ opacity: 0 }}
          className="fixed inset-0 z-50 flex items-center justify-center bg-black/50 p-4 backdrop-blur-sm"
          onClick={() => setShowOverride(false)}
        >
          <motion.div
            initial={{ scale: 0.9, opacity: 0 }}
            animate={{ scale: 1, opacity: 1 }}
            exit={{ scale: 0.9, opacity: 0 }}
            onClick={(e) => e.stopPropagation()}
            className="w-full max-w-md rounded-2xl border-2 border-red-500/50 bg-gradient-to-br from-red-500/20 to-orange-500/20 p-6 backdrop-blur-md"
          >
            <div className="mb-6 flex items-center gap-3">
              <div className="rounded-full bg-red-500/20 p-3">
                <Shield size={24} className="text-red-400" />
              </div>
              <div>
                <h3 className="text-xl font-bold text-white">Emergency Override</h3>
                <p className="text-sm text-white/70">
                  Confirm identity to bypass safety controls.
                </p>
              </div>
            </div>

            <div className="space-y-4">
              {overrideStatus && (
                <div
                  className={`rounded-lg border px-4 py-3 text-sm ${
                    overrideStatus.status === "banned"
                      ? "border-red-500/50 bg-red-500/10 text-red-200"
                      : overrideStatus.status === "warned"
                        ? "border-yellow-500/50 bg-yellow-500/10 text-yellow-100"
                        : "border-blue-500/40 bg-blue-500/10 text-blue-100"
                  }`}
                >
                  <p className="font-semibold">
                    Override status: {overrideStatus.status}
                  </p>
                  <p className="mt-1">{overrideStatus.message}</p>
                  <p className="mt-2 text-xs opacity-80">
                    Total overrides: {overrideStatus.total_override_count} | Suspicious overrides: {overrideStatus.suspicious_override_count}
                  </p>
                </div>
              )}

              <div>
                <label className="mb-2 block text-sm font-medium text-white/80">
                  Emergency Reason
                </label>
                <select
                  value={emergencyReason}
                  onChange={(e) => setEmergencyReason(e.target.value)}
                  className="w-full rounded-lg border border-white/20 bg-white/5 px-4 py-2 text-white transition focus:border-red-500 focus:outline-none"
                >
                  <option value="" className="bg-slate-100 text-slate-900">
                    Select reason...
                  </option>
                  <option value="Medical Emergency" className="bg-slate-100 text-slate-900">
                    Medical Emergency
                  </option>
                  <option value="Police Emergency" className="bg-slate-100 text-slate-900">
                    Police Emergency
                  </option>
                  <option value="Fire Emergency" className="bg-slate-100 text-slate-900">
                    Fire Emergency
                  </option>
                  <option value="Family Emergency" className="bg-slate-100 text-slate-900">
                    Family Emergency
                  </option>
                  <option value="Time Critical" className="bg-slate-100 text-slate-900">
                    Time Critical
                  </option>
                </select>
              </div>

              <div>
                <label className="mb-2 block text-sm font-medium text-white/80">
                  Account Password
                </label>
                <div className="relative">
                  <input
                    type="password"
                    value={overridePassword}
                    onChange={(e) => setOverridePassword(e.target.value)}
                    className="w-full rounded-lg border border-white/20 bg-white/5 px-4 py-2 pr-10 text-white transition focus:border-red-500 focus:outline-none"
                    placeholder="Enter your password"
                  />
                  <Lock size={16} className="absolute right-3 top-3 text-white/40" />
                </div>
              </div>

              <div className="flex gap-3 pt-4">
                <motion.button
                  whileHover={{ scale: 1.02 }}
                  whileTap={{ scale: 0.98 }}
                  onClick={() => setShowOverride(false)}
                  className="flex-1 rounded-lg bg-white/10 py-2 font-semibold text-white transition hover:bg-white/20"
                >
                  Cancel
                </motion.button>
                <motion.button
                  whileHover={{ scale: 1.02 }}
                  whileTap={{ scale: 0.98 }}
                  onClick={handleOverride}
                  disabled={overrideLoading}
                  className="flex-1 rounded-lg bg-red-500 py-2 font-semibold text-white transition hover:bg-red-600 disabled:cursor-not-allowed disabled:opacity-50"
                >
                  {overrideLoading ? "Verifying..." : "Override"}
                </motion.button>
              </div>

              {overrideStatus?.requires_admin_reset && !overrideStatus?.reset_requested && (
                <motion.button
                  whileHover={{ scale: 1.01 }}
                  whileTap={{ scale: 0.99 }}
                  onClick={handleResetRequest}
                  disabled={overrideLoading}
                  className="w-full rounded-lg border border-yellow-500/50 bg-yellow-500/10 py-2 font-semibold text-yellow-100 transition hover:bg-yellow-500/20 disabled:cursor-not-allowed disabled:opacity-50"
                >
                  Request admin reset
                </motion.button>
              )}
            </div>
          </motion.div>
        </motion.div>
      )}
    </motion.div>
  );
}

function RiskFactor({ label, value }) {
  const normalizedValue = Math.max(0, Math.min(100, Number(value) || 0));

  const getColor = (val) => {
    if (val < 33) return "bg-green-500";
    if (val < 66) return "bg-yellow-500";
    return "bg-red-500";
  };

  return (
    <div className="flex min-w-0 items-center justify-between gap-4 text-sm">
      <span className="min-w-0 break-words text-white/70">{label}</span>
      <div className="flex shrink-0 items-center gap-2">
        <div className="h-2 w-20 overflow-hidden rounded-full bg-white/10">
          <motion.div
            initial={{ width: 0 }}
            animate={{ width: `${normalizedValue}%` }}
            transition={{ duration: 0.8 }}
            className={`h-full ${getColor(normalizedValue)}`}
          />
        </div>
        <span className="w-10 text-right text-xs text-white/60">
          {Math.round(normalizedValue)}%
        </span>
      </div>
    </div>
  );
}
