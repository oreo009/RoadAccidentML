import { useState, useEffect } from "react";
import { Routes, Route, Navigate, useNavigate } from "react-router-dom";
import DashboardPage from "./pages/DashboardPage";
import Hero from "./components/Hero";
import Login from "./components/Login";
import SignUp from "./components/SignUp";
import AdminPanel from "./components/AdminPanel";
import Navbar from "./components/Navbar";
import { Toaster } from "react-hot-toast";
import { getUser, isAuthenticated } from "./utils/auth.js";
import { getTheme, applyTheme } from "./utils/theme.js";
import { runSystemCheck } from "./utils/systemCheck.js";

const ProtectedRoute = ({ children }) => {
  return isAuthenticated() ? children : <Navigate to="/login" replace />;
};

const AdminRoute = ({ children }) => {
  const user = getUser();
  return (isAuthenticated() && user?.email === "admin@example.com") ? children : <Navigate to="/dashboard" replace />;
};

function DashboardLayout() {
  const navigate = useNavigate();
  const [start, setStart] = useState(false);
  const [currentTheme, setCurrentTheme] = useState(getTheme());

  useEffect(() => {
    const savedState = localStorage.getItem("dashboard-start");
    if (savedState === "true") {
      setStart(true);
    }
  }, []);

  const handleStart = () => {
    setStart(true);
    localStorage.setItem("dashboard-start", "true");
  };

  const handleLogout = () => {
    localStorage.removeItem("auth");
    navigate("/login", { replace: true });
  };

  return (
    <div className={`${currentTheme === "light" ? "bg-white text-black" : "bg-black text-white"} min-h-screen overflow-x-hidden`}>
      <Navbar onLogout={handleLogout} onThemeChange={setCurrentTheme} />

      <Hero onStart={handleStart} />

      <section id="dashboard" className="py-16">
        <div className="container mx-auto px-4">
          <div className="mb-10 text-center">
            <p className="text-sm uppercase tracking-[0.3em] text-blue-300">Dashboard overview</p>
            <h2 className="text-4xl font-bold mt-4 text-white">Live risk insights</h2>
            <p className="text-white/70 mt-3 max-w-2xl mx-auto">
              Access the latest prediction metrics, risk percentages, and performance indicators for current conditions.
            </p>
          </div>
          <div className="grid gap-6 md:grid-cols-3">
            <PreviewCard title="Average Risk" value="42%" description="Predicted road risk across all monitored routes." />
            <PreviewCard title="Active Alerts" value="3" description="High-risk zones currently flagged by the AI." />
            <PreviewCard title="Prediction Accuracy" value="97%" description="Confidence level based on recent model performance." />
          </div>
        </div>
      </section>

      {start ? <DashboardPage /> : <DashboardPreview onStart={handleStart} />}

      <AboutSection />

      <Toaster
        position="bottom-right"
        toastOptions={{
          style: {
            background: "rgba(20, 20, 30, 0.95)",
            color: "#fff",
            border: "1px solid rgba(100, 200, 255, 0.2)",
            borderRadius: "8px",
            backdropFilter: "blur(10px)",
          },
        }}
      />
    </div>
  );
}

function DashboardPreview({ onStart }) {
  return (
    <section className="py-16 bg-white/5">
      <div className="container mx-auto px-4">
        <div className="mb-10 text-center">
          <p className="text-sm uppercase tracking-[0.3em] text-blue-300">Interactive demo</p>
          <h2 className="text-4xl font-bold mt-4 text-white">Dashboard preview</h2>
          <p className="text-white/70 mt-3 max-w-2xl mx-auto">
            Get a quick glance at how the accident risk dashboard presents real-time metrics and predictions.
          </p>
        </div>

        <div className="grid gap-6 md:grid-cols-3 mb-10">
          <PreviewCard title="Active sensors" value="128" description="Live traffic sensors feeding the AI model." />
          <PreviewCard title="Upcoming checks" value="7" description="New risk areas scheduled for analysis." />
          <PreviewCard title="Response time" value="50ms" description="Average analysis latency for each request." />
        </div>

        <div className="text-center">
          <button
            onClick={onStart}
            className="px-8 py-4 bg-gradient-to-r from-blue-500 to-purple-600 rounded-full font-semibold hover:shadow-lg transition"
          >
            Go to full dashboard
          </button>
        </div>
      </div>
    </section>
  );
}

function PreviewCard({ title, value, description }) {
  return (
    <div className="rounded-3xl border border-white/10 bg-black/40 p-6 backdrop-blur-lg">
      <p className="text-sm uppercase tracking-[0.3em] text-blue-300 mb-4">{title}</p>
      <p className="text-4xl font-bold text-white mb-3">{value}</p>
      <p className="text-white/70">{description}</p>
    </div>
  );
}

function AboutSection() {
  return (
    <section id="about" className="py-16 bg-slate-950/80">
      <div className="container mx-auto px-4">
        <div className="grid gap-10 lg:grid-cols-2 items-center">
          <div>
            <p className="text-sm uppercase tracking-[0.3em] text-blue-300">About the platform</p>
            <h2 className="text-4xl font-bold mt-4 text-white">Built for safer roads</h2>
            <p className="text-white/70 mt-4 max-w-2xl leading-relaxed">
              SafeRoad is an AI-powered accident risk prediction system designed to help drivers and planners make smarter decisions. It combines traffic, weather, speed, and road data to generate easy-to-read risk insights.
            </p>
            <ul className="mt-8 space-y-4 text-white/80">
              <li>• Real-time risk scoring for road safety</li>
              <li>• Interactive dashboard with live metrics</li>
              <li>• Demo authentication and theme controls</li>
            </ul>
          </div>
          <div className="rounded-3xl border border-white/10 bg-white/5 p-8 shadow-2xl">
            <h3 className="text-2xl font-bold text-white mb-4">Why it matters</h3>
            <p className="text-white/70 leading-relaxed">
              By visualizing accident probability, this dashboard helps users stay aware of risk factors and encourages safer route planning in a modern and accessible interface.
            </p>
          </div>
        </div>
      </div>
    </section>
  );
}

export default function App() {
  useEffect(() => {
    runSystemCheck();
    const theme = getTheme();
    applyTheme(theme);
  }, []);

  const initialPath = isAuthenticated() ? "/dashboard" : getUser() ? "/login" : "/signup";

  return (
    <Routes>
      <Route path="/signup" element={<SignUp />} />
      <Route path="/login" element={<Login />} />
      <Route path="/dashboard" element={<ProtectedRoute><DashboardLayout /></ProtectedRoute>} />
      <Route path="/admin" element={<AdminRoute><AdminPanel /></AdminRoute>} />
      <Route path="*" element={<Navigate to={initialPath} replace />} />
    </Routes>
  );
}