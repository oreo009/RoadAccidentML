import { motion } from "framer-motion";
import {
  BarChart3,
  Cloud,
  AlertCircle,
  Activity,
  TrendingUp,
  TrendingDown,
} from "lucide-react";
import {
  LineChart,
  Line,
  BarChart,
  Bar,
  XAxis,
  YAxis,
  CartesianGrid,
  Tooltip,
  ResponsiveContainer,
} from "recharts";

export default function DashboardCards() {
  // Sample data for charts
  const riskTrendData = [
    { time: "00:00", risk: 35 },
    { time: "04:00", risk: 28 },
    { time: "08:00", risk: 62 },
    { time: "12:00", risk: 45 },
    { time: "16:00", risk: 72 },
    { time: "20:00", risk: 38 },
    { time: "24:00", risk: 42 },
  ];

  const factorData = [
    { name: "Traffic", value: 65 },
    { name: "Weather", value: 40 },
    { name: "Speed", value: 55 },
    { name: "Time", value: 30 },
    { name: "Road", value: 50 },
  ];

  return (
    <div className="space-y-6">
      {/* Top Cards */}
      <div className="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-4 gap-4">
        <DashboardCard
          icon={Cloud}
          label="Traffic Density"
          value="High"
          trend="↑ 12%"
          trendColor="text-red-400"
          bgGradient="from-blue-500/20 to-cyan-500/20"
          borderColor="border-blue-500/30"
        />
        <DashboardCard
          icon={Cloud}
          label="Weather Condition"
          value="Rainy"
          trend="Worsening"
          trendColor="text-yellow-400"
          bgGradient="from-yellow-500/20 to-orange-500/20"
          borderColor="border-yellow-500/30"
        />
        <DashboardCard
          icon={AlertCircle}
          label="Current Risk Score"
          value="62"
          trend="↑ 8%"
          trendColor="text-orange-400"
          bgGradient="from-orange-500/20 to-red-500/20"
          borderColor="border-orange-500/30"
        />
        <DashboardCard
          icon={Activity}
          label="Live Status"
          value="⚠ Warning"
          trend="2.5h data"
          trendColor="text-white/60"
          bgGradient="from-purple-500/20 to-pink-500/20"
          borderColor="border-purple-500/30"
        />
      </div>

      {/* Charts Section */}
      <div className="grid grid-cols-1 lg:grid-cols-2 gap-6">
        {/* Risk Trend Chart */}
        <motion.div
          initial={{ opacity: 0, y: 20 }}
          animate={{ opacity: 1, y: 0 }}
          transition={{ delay: 0.2 }}
          className="bg-gradient-to-br from-blue-500/10 to-purple-500/10 border border-white/10 rounded-2xl p-6 backdrop-blur-md"
        >
          <h3 className="text-lg font-bold text-white mb-4 flex items-center gap-2">
            <TrendingUp size={20} className="text-blue-400" />
            Risk Trend (24 Hours)
          </h3>
          <ResponsiveContainer width="100%" height={250}>
            <LineChart data={riskTrendData}>
              <defs>
                <linearGradient id="lineGrad" x1="0" y1="0" x2="0" y2="1">
                  <stop offset="0%" stopColor="rgba(59, 130, 246, 0.8)" />
                  <stop offset="100%" stopColor="rgba(59, 130, 246, 0)" />
                </linearGradient>
              </defs>
              <CartesianGrid strokeDasharray="3 3" stroke="rgba(255,255,255,0.1)" />
              <XAxis stroke="rgba(255,255,255,0.5)" />
              <YAxis stroke="rgba(255,255,255,0.5)" />
              <Tooltip
                contentStyle={{
                  backgroundColor: "rgba(20, 20, 30, 0.8)",
                  border: "1px solid rgba(100, 200, 255, 0.3)",
                  borderRadius: "8px",
                }}
                labelStyle={{ color: "#fff" }}
              />
              <Line
                type="monotone"
                dataKey="risk"
                stroke="url(#lineGrad)"
                strokeWidth={3}
                dot={{ fill: "rgba(59, 130, 246, 0.8)", r: 4 }}
                activeDot={{ r: 6 }}
              />
            </LineChart>
          </ResponsiveContainer>
        </motion.div>

        {/* Contributing Factors Chart */}
        <motion.div
          initial={{ opacity: 0, y: 20 }}
          animate={{ opacity: 1, y: 0 }}
          transition={{ delay: 0.3 }}
          className="bg-gradient-to-br from-purple-500/10 to-pink-500/10 border border-white/10 rounded-2xl p-6 backdrop-blur-md"
        >
          <h3 className="text-lg font-bold text-white mb-4 flex items-center gap-2">
            <BarChart3 size={20} className="text-purple-400" />
            Contributing Factors
          </h3>
          <ResponsiveContainer width="100%" height={250}>
            <BarChart data={factorData}>
              <defs>
                <linearGradient id="barGrad" x1="0" y1="0" x2="0" y2="1">
                  <stop offset="0%" stopColor="rgba(168, 85, 247, 0.8)" />
                  <stop offset="100%" stopColor="rgba(236, 72, 153, 0.6)" />
                </linearGradient>
              </defs>
              <CartesianGrid strokeDasharray="3 3" stroke="rgba(255,255,255,0.1)" />
              <XAxis stroke="rgba(255,255,255,0.5)" />
              <YAxis stroke="rgba(255,255,255,0.5)" />
              <Tooltip
                contentStyle={{
                  backgroundColor: "rgba(20, 20, 30, 0.8)",
                  border: "1px solid rgba(168, 85, 247, 0.3)",
                  borderRadius: "8px",
                }}
                labelStyle={{ color: "#fff" }}
              />
              <Bar dataKey="value" fill="url(#barGrad)" radius={[8, 8, 0, 0]} />
            </BarChart>
          </ResponsiveContainer>
        </motion.div>
      </div>

      {/* Statistics Grid */}
      <motion.div
        initial={{ opacity: 0, y: 20 }}
        animate={{ opacity: 1, y: 0 }}
        transition={{ delay: 0.4 }}
        className="grid grid-cols-1 sm:grid-cols-2 gap-4"
      >
        <StatisticCard
          label="Avg. Daily Risk"
          value="52.4"
          unit="%"
          icon={TrendingUp}
          trend="↓ 3.2% vs last week"
        />
        <StatisticCard
          label="Peak Risk Hour"
          value="16:00"
          unit=""
          icon={TrendingDown}
          trend="Daily pattern"
        />
      </motion.div>
    </div>
  );
}

function DashboardCard({
  icon: Icon,
  label,
  value,
  trend,
  trendColor,
  bgGradient,
  borderColor,
}) {
  return (
    <motion.div
      whileHover={{ y: -5, borderColor: "rgba(59, 130, 246, 0.5)" }}
      className={`bg-gradient-to-br ${bgGradient} border ${borderColor} rounded-xl p-4 backdrop-blur-md transition cursor-pointer`}
    >
      <div className="flex items-start justify-between mb-3">
        <Icon size={24} className="text-blue-400" />
        <motion.span
          animate={{ opacity: [0.7, 1, 0.7] }}
          transition={{ duration: 2, repeat: Infinity }}
          className="w-2 h-2 bg-blue-400 rounded-full"
        />
      </div>
      <p className="text-white/70 text-sm mb-1">{label}</p>
      <p className="text-2xl font-bold text-white mb-2">{value}</p>
      <p className={`text-xs ${trendColor}`}>{trend}</p>
    </motion.div>
  );
}

function StatisticCard({ label, value, unit, icon: Icon, trend }) {
  return (
    <div className="bg-gradient-to-br from-white/5 to-white/10 border border-white/10 rounded-xl p-6 backdrop-blur-md">
      <div className="flex items-center justify-between mb-3">
        <p className="text-white/70 text-sm">{label}</p>
        <Icon size={20} className="text-blue-400" />
      </div>
      <div className="flex items-baseline gap-2 mb-2">
        <p className="text-3xl font-bold text-white">{value}</p>
        <p className="text-sm text-white/60">{unit}</p>
      </div>
      <p className="text-xs text-white/50">{trend}</p>
    </div>
  );
}
