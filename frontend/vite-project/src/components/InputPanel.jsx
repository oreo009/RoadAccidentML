import { useState } from "react";
import { motion } from "framer-motion";
import {
  Cloud,
  Clock,
  Zap,
  Navigation,
  TrendingUp,
  Send,
} from "lucide-react";

export default function InputPanel({ onPredict, isLoading, theme = "dark" }) {
  const [formData, setFormData] = useState({
    trafficLevel: 5,
    weather: "clear",
    timeOfDay: "afternoon",
    roadType: "highway",
    speed: 60,
  });

  const [errors, setErrors] = useState({});

  const handleInputChange = (e) => {
    const { name, value } = e.target;
    setFormData((prev) => ({
      ...prev,
      [name]: name === "trafficLevel" || name === "speed" ? parseInt(value, 10) : value,
    }));
    if (errors[name]) {
      setErrors((prev) => ({ ...prev, [name]: "" }));
    }
  };

  const validateForm = () => {
    const newErrors = {};
    if (formData.trafficLevel < 0 || formData.trafficLevel > 10) {
      newErrors.trafficLevel = "Traffic level must be 0-10";
    }
    if (formData.speed < 0 || formData.speed > 150) {
      newErrors.speed = "Speed must be 0-150 km/h";
    }
    setErrors(newErrors);
    return Object.keys(newErrors).length === 0;
  };

  const handleSubmit = (e) => {
    e.preventDefault();
    if (validateForm()) {
      onPredict(formData);
    }
  };

  return (
    <motion.div
      initial={{ opacity: 0, x: -30 }}
      animate={{ opacity: 1, x: 0 }}
      transition={{ duration: 0.6 }}
      className="min-w-0 overflow-hidden rounded-2xl border border-white/10 bg-gradient-to-br from-blue-500/10 to-purple-500/10 p-6 backdrop-blur-md transition hover:border-blue-500/30 md:p-8"
    >
      <h2 className="mb-6 flex items-center gap-2 text-2xl font-bold text-white">
        <Zap className="text-yellow-400" size={28} />
        Prediction Input
      </h2>

      <form onSubmit={handleSubmit} className="space-y-6">
        <FormGroup label="Traffic Level" icon={TrendingUp}>
          <div className="space-y-2">
            <input
              type="range"
              name="trafficLevel"
              min="0"
              max="10"
              value={formData.trafficLevel}
              onChange={handleInputChange}
              className="h-2 w-full cursor-pointer appearance-none rounded-lg bg-white/10 accent-blue-500"
            />
            <div className="flex items-center justify-between gap-3">
              <span className="text-sm text-white/60">Light Traffic</span>
              <motion.span
                key={formData.trafficLevel}
                initial={{ scale: 1.2, opacity: 0 }}
                animate={{ scale: 1, opacity: 1 }}
                className="text-lg font-bold text-blue-400"
              >
                {formData.trafficLevel}/10
              </motion.span>
              <span className="text-sm text-white/60">Heavy Traffic</span>
            </div>
          </div>
          {errors.trafficLevel && (
            <p className="text-sm text-red-400">{errors.trafficLevel}</p>
          )}
        </FormGroup>

        <FormGroup label="Weather Condition" icon={Cloud}>
          <select
            name="weather"
            value={formData.weather}
            onChange={handleInputChange}
            className={getSelectClassName(theme)}
          >
            <option value="clear" className="bg-slate-100 text-slate-900">
              Clear
            </option>
            <option value="cloudy" className="bg-slate-100 text-slate-900">
              Cloudy
            </option>
            <option value="rain" className="bg-slate-100 text-slate-900">
              Rain
            </option>
            <option value="snow" className="bg-slate-100 text-slate-900">
              Snow
            </option>
            <option value="fog" className="bg-slate-100 text-slate-900">
              Fog
            </option>
          </select>
        </FormGroup>

        <FormGroup label="Time of Day" icon={Clock}>
          <select
            name="timeOfDay"
            value={formData.timeOfDay}
            onChange={handleInputChange}
            className={getSelectClassName(theme)}
          >
            <option value="morning" className="bg-slate-100 text-slate-900">
              Morning (6-12)
            </option>
            <option value="afternoon" className="bg-slate-100 text-slate-900">
              Afternoon (12-18)
            </option>
            <option value="evening" className="bg-slate-100 text-slate-900">
              Evening (18-21)
            </option>
            <option value="night" className="bg-slate-100 text-slate-900">
              Night (21-6)
            </option>
          </select>
        </FormGroup>

        <FormGroup label="Road Type" icon={Navigation}>
          <div className="grid grid-cols-2 gap-2">
            {["highway", "city", "rural", "urban"].map((type) => (
              <RoadTypeButton
                key={type}
                type={type}
                selected={formData.roadType === type}
                onClick={() => setFormData((prev) => ({ ...prev, roadType: type }))}
              />
            ))}
          </div>
        </FormGroup>

        <FormGroup label="Speed (km/h)" icon={Zap}>
          <input
            type="number"
            name="speed"
            min="0"
            max="150"
            value={formData.speed}
            onChange={handleInputChange}
            className={`w-full rounded-lg border border-white/10 bg-white/5 px-4 py-2 ${
              theme === "light" ? "text-slate-900" : "text-white"
            } transition focus:border-blue-500 focus:outline-none`}
            placeholder="Enter speed in km/h"
          />
          {errors.speed && <p className="text-sm text-red-400">{errors.speed}</p>}
        </FormGroup>

        <motion.button
          type="submit"
          disabled={isLoading}
          whileHover={{ scale: 1.02 }}
          whileTap={{ scale: 0.98 }}
          className={`flex w-full items-center justify-center gap-2 rounded-lg py-3 font-semibold transition ${
            isLoading
              ? "cursor-not-allowed bg-gray-600"
              : "bg-gradient-to-r from-blue-500 to-purple-600 hover:shadow-lg hover:shadow-blue-500/50"
          }`}
        >
          {isLoading ? (
            <>
              <motion.div
                animate={{ rotate: 360 }}
                transition={{ duration: 1, repeat: Infinity, ease: "linear" }}
                className="h-5 w-5 rounded-full border-2 border-white border-t-transparent"
              />
              Analyzing...
            </>
          ) : (
            <>
              <Send size={20} />
              Get Prediction
            </>
          )}
        </motion.button>
      </form>

      <motion.div
        initial={{ opacity: 0, y: 10 }}
        animate={{ opacity: 1, y: 0 }}
        transition={{ delay: 0.3 }}
        className="mt-6 rounded-lg border border-blue-500/20 bg-blue-500/10 p-4"
      >
        <p className="text-xs text-blue-300">
          <strong>Tip:</strong> Adjust parameters in real-time to see how
          different conditions affect risk levels.
        </p>
      </motion.div>
    </motion.div>
  );
}

function FormGroup({ label, icon: Icon, children }) {
  return (
    <div>
      <label className="mb-3 flex items-center gap-2 font-semibold text-white">
        <Icon size={18} className="text-blue-400" />
        {label}
      </label>
      {children}
    </div>
  );
}

function RoadTypeButton({ type, selected, onClick }) {
  const labels = {
    highway: "Highway",
    city: "City",
    urban: "Urban",
    rural: "Rural",
  };

  return (
    <motion.button
      type="button"
      onClick={onClick}
      whileHover={{ scale: 1.03 }}
      whileTap={{ scale: 0.97 }}
      className={`rounded-lg px-3 py-2 text-sm font-medium transition ${
        selected
          ? "border border-blue-400 bg-blue-500/60 text-white shadow-lg shadow-blue-500/30"
          : "border border-white/10 bg-white/5 text-white/70 hover:bg-white/10"
      }`}
    >
      {labels[type]}
    </motion.button>
  );
}

function getSelectClassName(theme) {
  return `w-full rounded-lg border border-white/10 bg-white/5 px-4 py-2 ${
    theme === "light" ? "text-slate-900" : "text-white"
  } transition hover:bg-white/10 focus:border-blue-500 focus:outline-none`;
}
