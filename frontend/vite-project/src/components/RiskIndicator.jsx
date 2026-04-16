import { motion } from "framer-motion";

export default function RiskIndicator({ riskScore = 0 }) {
  // Risk score should be 0-100
  const normalizedScore = Math.min(Math.max(riskScore, 0), 100);
  const angle = (normalizedScore / 100) * 180 - 90; // -90 to 90 degrees

  const getRiskLabel = (score) => {
    if (score < 33) return "Low Risk";
    if (score < 66) return "Medium Risk";
    return "High Risk";
  };

  const getRiskColor = (score) => {
    if (score < 33) return "from-green-400 to-emerald-500";
    if (score < 66) return "from-yellow-400 to-orange-500";
    return "from-red-400 to-red-600";
  };

  const getRiskTextColor = (score) => {
    if (score < 33) return "text-green-400";
    if (score < 66) return "text-yellow-400";
    return "text-red-400";
  };

  const getBackgroundGlow = (score) => {
    if (score < 33) return "shadow-green-500/50";
    if (score < 66) return "shadow-yellow-500/50";
    return "shadow-red-500/50";
  };

  return (
    <motion.div
      initial={{ opacity: 0, scale: 0.8 }}
      animate={{ opacity: 1, scale: 1 }}
      transition={{ duration: 0.6 }}
      className="flex flex-col items-center justify-center"
    >
      {/* Circular Gauge */}
      <div className="relative w-56 h-56 md:w-72 md:h-72">
        {/* Background circle with gradient */}
        <svg
          className="absolute inset-0 w-full h-full"
          viewBox="0 0 200 200"
        >
          {/* Outer glow */}
          <defs>
            <radialGradient id="gaugeGlow" cx="50%" cy="50%" r="50%">
              <stop offset="0%" stopColor="rgba(100, 200, 255, 0.1)" />
              <stop offset="100%" stopColor="rgba(100, 200, 255, 0)" />
            </radialGradient>

            {/* Gradient for the needle */}
            <linearGradient id="needleGradient" x1="0%" y1="0%" x2="100%" y2="0%">
              <stop offset="0%" stopColor="rgba(255, 255, 255, 0.3)" />
              <stop offset="50%" stopColor="rgba(255, 255, 255, 1)" />
              <stop offset="100%" stopColor="rgba(255, 255, 255, 0.3)" />
            </linearGradient>
          </defs>

          {/* Background gauge */}
          <circle cx="100" cy="100" r="95" fill="url(#gaugeGlow)" />

          {/* Outer ring */}
          <circle
            cx="100"
            cy="100"
            r="95"
            fill="none"
            stroke="rgba(100, 200, 255, 0.2)"
            strokeWidth="2"
          />

          {/* Risk zones - Green (0-33) */}
          <path
            d="M 100,10 A 90,90 0 0,1 163.4,29.4"
            fill="none"
            stroke="rgba(34, 197, 94, 0.3)"
            strokeWidth="8"
          />

          {/* Risk zones - Yellow (33-66) */}
          <path
            d="M 163.4,29.4 A 90,90 0 0,1 190,100"
            fill="none"
            stroke="rgba(250, 204, 21, 0.3)"
            strokeWidth="8"
          />

          {/* Risk zones - Red (66-100) */}
          <path
            d="M 190,100 A 90,90 0 0,1 100,190"
            fill="none"
            stroke="rgba(239, 68, 68, 0.3)"
            strokeWidth="8"
          />

          {/* Center circle */}
          <circle cx="100" cy="100" r="20" fill="rgba(20, 20, 30, 0.8)" />
          <circle
            cx="100"
            cy="100"
            r="20"
            fill="none"
            stroke="rgba(100, 200, 255, 0.3)"
            strokeWidth="1"
          />

          {/* Needle */}
          <motion.line
            animate={{ rotate: angle }}
            transition={{ duration: 0.8, ease: "easeOut" }}
            x1="100"
            y1="100"
            x2="100"
            y2="25"
            stroke="url(#needleGradient)"
            strokeWidth="4"
            strokeLinecap="round"
            style={{ transformOrigin: "100px 100px" }}
          />

          {/* Needle tip glow */}
          <motion.circle
            animate={{ rotate: angle }}
            transition={{ duration: 0.8, ease: "easeOut" }}
            cx="100"
            cy="25"
            r="5"
            fill="rgba(255, 255, 255, 0.6)"
            style={{ transformOrigin: "100px 100px" }}
          />
        </svg>

        {/* Center dot with glow */}
        <motion.div
          className={`absolute top-1/2 left-1/2 -translate-x-1/2 -translate-y-1/2 w-8 h-8 bg-gradient-to-br from-white to-blue-300 rounded-full shadow-lg ${getBackgroundGlow(
            normalizedScore
          )}`}
          animate={{ boxShadow: `0 0 20px ${getBackgroundGlow(normalizedScore)}` }}
        />
      </div>

      {/* Score Value */}
      <motion.div
        animate={{ opacity: [0.8, 1, 0.8] }}
        transition={{ duration: 2, repeat: Infinity }}
        className="mt-8 text-center"
      >
        <p className="text-5xl md:text-6xl font-bold text-white mb-2">
          {Math.round(normalizedScore)}
        </p>
        <p className={`text-2xl font-semibold ${getRiskTextColor(normalizedScore)}`}>
          {getRiskLabel(normalizedScore)}
        </p>
      </motion.div>

      {/* Recommendations */}
      <motion.div
        initial={{ opacity: 0, y: 10 }}
        animate={{ opacity: 1, y: 0 }}
        transition={{ delay: 0.4 }}
        className="mt-6 p-4 bg-gradient-to-r from-blue-500/10 to-purple-500/10 border border-blue-500/20 rounded-lg backdrop-blur"
      >
        <p className="text-sm text-white/80">
          {normalizedScore < 33 && "✓ Safe to drive. Conditions are favorable."}
          {normalizedScore >= 33 &&
            normalizedScore < 66 &&
            "⚠ Exercise caution. Maintain safe speed."}
          {normalizedScore >= 66 && "🚨 High risk detected. Avoid this route."}
        </p>
      </motion.div>
    </motion.div>
  );
}
