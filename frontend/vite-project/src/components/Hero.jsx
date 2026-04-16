import { useEffect, useRef } from "react";
import { motion } from "framer-motion";
import { ArrowRight } from "lucide-react";

export default function Hero({ onStart }) {
  const canvasRef = useRef(null);

  useEffect(() => {
    const canvas = canvasRef.current;
    if (!canvas) return;

    const ctx = canvas.getContext("2d");
    canvas.width = window.innerWidth;
    canvas.height = window.innerHeight;

    const particles = Array.from({ length: 50 }, () => ({
      x: Math.random() * canvas.width,
      y: Math.random() * canvas.height,
      vx: (Math.random() - 0.5) * 1,
      vy: (Math.random() - 0.5) * 1,
      radius: Math.random() * 2 + 1,
      opacity: Math.random() * 0.5 + 0.3,
    }));

    const animate = () => {
      ctx.fillStyle = "rgba(0, 0, 0, 0.1)";
      ctx.fillRect(0, 0, canvas.width, canvas.height);

      particles.forEach((p) => {
        p.x += p.vx;
        p.y += p.vy;

        if (p.x < 0) p.x = canvas.width;
        if (p.x > canvas.width) p.x = 0;
        if (p.y < 0) p.y = canvas.height;
        if (p.y > canvas.height) p.y = 0;

        ctx.fillStyle = `rgba(100, 200, 255, ${p.opacity})`;
        ctx.beginPath();
        ctx.arc(p.x, p.y, p.radius, 0, Math.PI * 2);
        ctx.fill();
      });

      requestAnimationFrame(animate);
    };

    animate();

    const handleResize = () => {
      canvas.width = window.innerWidth;
      canvas.height = window.innerHeight;
    };

    window.addEventListener("resize", handleResize);
    return () => window.removeEventListener("resize", handleResize);
  }, []);

  const scrollToSection = (id) => {
    const el = document.getElementById(id);
    el?.scrollIntoView({ behavior: "smooth", block: "start" });
  };

  const handleStartClick = () => {
    onStart?.();
    scrollToSection("dashboard");
  };

  const handleLearnMoreClick = () => {
    scrollToSection("about");
  };

  return (
    <section id="home" className="relative min-h-screen flex items-center justify-center overflow-hidden pt-16">
      {/* Animated Background */}
      <canvas
        ref={canvasRef}
        className="absolute inset-0 opacity-40"
      />

      {/* Gradient Background */}
      <div className="absolute inset-0 bg-gradient-to-br from-blue-950 via-black to-purple-950 opacity-80" />

      {/* Content */}
      <div className="relative z-10 text-center px-4 max-w-4xl mx-auto">
        <motion.div
          initial={{ opacity: 0, y: 20 }}
          animate={{ opacity: 1, y: 0 }}
          transition={{ duration: 0.8, delay: 0.2 }}
        >
          <h1 className="text-5xl md:text-7xl font-bold mb-6 bg-gradient-to-r from-blue-400 via-purple-400 to-pink-400 bg-clip-text text-transparent leading-tight">
            AI Accident Risk
            <br />
            Prediction System
          </h1>
        </motion.div>

        <motion.p
          initial={{ opacity: 0, y: 20 }}
          animate={{ opacity: 1, y: 0 }}
          transition={{ duration: 0.8, delay: 0.4 }}
          className="text-lg md:text-xl text-white/70 mb-8 max-w-2xl mx-auto leading-relaxed"
        >
          Harness the power of real-time AI to predict and prevent traffic
          accidents before they happen. Make roads safer with predictive
          intelligence.
        </motion.p>

        <motion.div
          initial={{ opacity: 0, y: 20 }}
          animate={{ opacity: 1, y: 0 }}
          transition={{ duration: 0.8, delay: 0.6 }}
          className="flex flex-col sm:flex-row justify-center gap-4"
        >
          <motion.button
            onClick={handleStartClick}
            whileHover={{ scale: 1.05, boxShadow: "0 0 30px rgba(59, 130, 246, 0.5)" }}
            whileTap={{ scale: 0.95 }}
            className="px-8 py-4 bg-gradient-to-r from-blue-500 to-purple-600 rounded-lg font-semibold flex items-center justify-center gap-2 hover:shadow-lg transition group"
          >
            Start Prediction
            <ArrowRight size={20} className="group-hover:translate-x-1 transition" />
          </motion.button>

          <motion.button
            onClick={handleLearnMoreClick}
            whileHover={{ scale: 1.05 }}
            whileTap={{ scale: 0.95 }}
            className="px-8 py-4 border border-white/30 rounded-lg font-semibold hover:bg-white/5 transition backdrop-blur"
          >
            Learn More
          </motion.button>
        </motion.div>

        {/* Stats */}
        <motion.div
          initial={{ opacity: 0, y: 40 }}
          animate={{ opacity: 1, y: 0 }}
          transition={{ duration: 0.8, delay: 0.8 }}
          className="grid grid-cols-3 gap-4 md:gap-8 mt-16 md:mt-20"
        >
          <StatCard number="99.8%" label="Accuracy Rate" />
          <StatCard number="50ms" label="Response Time" />
          <StatCard number="1M+" label="Data Points" />
        </motion.div>
      </div>

      {/* Floating Elements */}
      <FloatingElement
        delay={0}
        className="absolute top-20 left-10 w-20 h-20 bg-blue-500/20 rounded-full blur-3xl"
      />
      <FloatingElement
        delay={2}
        className="absolute bottom-40 right-10 w-32 h-32 bg-purple-500/20 rounded-full blur-3xl"
      />
      <FloatingElement
        delay={4}
        className="absolute top-1/2 right-1/4 w-24 h-24 bg-pink-500/20 rounded-full blur-3xl"
      />
    </section>
  );
}

function StatCard({ number, label }) {
  return (
    <motion.div
      whileHover={{ y: -10 }}
      className="p-4 backdrop-blur-md bg-white/5 border border-white/10 rounded-lg hover:border-blue-500/50 transition"
    >
      <p className="text-2xl md:text-3xl font-bold text-blue-400 mb-2">
        {number}
      </p>
      <p className="text-sm text-white/60">{label}</p>
    </motion.div>
  );
}

function FloatingElement({ delay, className }) {
  return (
    <motion.div
      animate={{ y: [0, 20, 0] }}
      transition={{ duration: 6, delay, repeat: Infinity }}
      className={className}
    />
  );
}
