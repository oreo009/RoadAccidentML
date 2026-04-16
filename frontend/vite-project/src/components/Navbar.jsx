import { useState } from "react";
import { motion } from "framer-motion";
import { Link } from "react-router-dom";
import { Menu, X, Home, BarChart3, Info, Sun, Moon, LogOut, Shield } from "lucide-react";
import { toggleTheme, getTheme } from "../utils/theme.js";
import { logout, getUser } from "../utils/auth.js";

export default function Navbar({ onLogout, onThemeChange }) {
  const [mobileMenuOpen, setMobileMenuOpen] = useState(false);
  const [currentTheme, setCurrentTheme] = useState(getTheme());

  const handleThemeToggle = () => {
    const newTheme = toggleTheme();
    setCurrentTheme(newTheme);
    if (onThemeChange) onThemeChange(newTheme);
  };

  const handleLogout = () => {
    logout();
    if (onLogout) onLogout();
  };

  return (
    <motion.nav
      initial={{ y: -100, opacity: 0 }}
      animate={{ y: 0, opacity: 1 }}
      transition={{ duration: 0.6, ease: "easeOut" }}
      className="fixed top-0 left-0 right-0 z-50 backdrop-blur-md bg-black/30 border-b border-white/10"
    >
      <div className="container mx-auto px-4">
        <div className="flex justify-between items-center h-16">
          {/* Logo */}
          <div className="flex items-center gap-2">
            <div className="w-8 h-8 bg-gradient-to-br from-blue-500 to-purple-600 rounded-lg flex items-center justify-center">
              <span className="text-white font-bold text-sm">AI</span>
            </div>
            <span className="font-bold text-lg bg-gradient-to-r from-blue-400 to-purple-400 bg-clip-text text-transparent">
              SafeRoad
            </span>
          </div>

          {/* Desktop Menu */}
          <div className="hidden md:flex items-center gap-4">
            <NavLink icon={Home} label="Home" href="#home" />
            <NavLink icon={BarChart3} label="Dashboard" href="#dashboard" />
            <NavLink icon={Info} label="About" href="#about" />
            {getUser()?.email === "admin@example.com" && (
              <NavLink icon={Shield} label="Admin" href="/admin" isRoute />
            )}

            {/* Theme Toggle */}
            <motion.button
              whileHover={{ scale: 1.05 }}
              whileTap={{ scale: 0.95 }}
              onClick={handleThemeToggle}
              className="p-2 rounded-lg bg-white/10 hover:bg-white/20 transition-colors"
              title={`Switch to ${currentTheme === 'light' ? 'dark' : 'light'} mode`}
            >
              {currentTheme === 'light' ? <Moon size={20} /> : <Sun size={20} />}
            </motion.button>

            {/* Logout */}
            <motion.button
              whileHover={{ scale: 1.05 }}
              whileTap={{ scale: 0.95 }}
              onClick={handleLogout}
              className="px-4 py-2 bg-red-500/20 hover:bg-red-500/30 text-red-400 rounded-lg font-medium transition flex items-center gap-2"
            >
              <LogOut size={16} />
              Logout
            </motion.button>
          </div>

          {/* Mobile Menu Button */}
          <button
            className="md:hidden text-white"
            onClick={() => setMobileMenuOpen(!mobileMenuOpen)}
          >
            {mobileMenuOpen ? <X size={24} /> : <Menu size={24} />}
          </button>
        </div>

        {/* Mobile Menu */}
        {mobileMenuOpen && (
          <motion.div
            initial={{ opacity: 0, y: -20 }}
            animate={{ opacity: 1, y: 0 }}
            className="md:hidden pb-4 flex flex-col gap-4"
          >
            <MobileNavLink icon={Home} label="Home" />
            <MobileNavLink icon={BarChart3} label="Dashboard" />
            <MobileNavLink icon={Info} label="About" />
            {getUser()?.email === "admin@example.com" && (
              <MobileNavLink icon={Shield} label="Admin" isRoute href="/admin" />
            )}

            {/* Theme Toggle Mobile */}
            <motion.button
              whileHover={{ scale: 1.05 }}
              whileTap={{ scale: 0.95 }}
              onClick={handleThemeToggle}
              className="w-full px-4 py-2 bg-white/10 hover:bg-white/20 rounded-lg font-medium flex items-center justify-center gap-2"
            >
              {currentTheme === 'light' ? <Moon size={20} /> : <Sun size={20} />}
              {currentTheme === 'light' ? 'Dark Mode' : 'Light Mode'}
            </motion.button>

            {/* Logout Mobile */}
            <motion.button
              whileHover={{ scale: 1.05 }}
              whileTap={{ scale: 0.95 }}
              onClick={handleLogout}
              className="w-full px-4 py-2 bg-red-500/20 hover:bg-red-500/30 text-red-400 rounded-lg font-medium flex items-center justify-center gap-2"
            >
              <LogOut size={16} />
              Logout
            </motion.button>
          </motion.div>
        )}
      </div>
    </motion.nav>
  );
}

function NavLink({ icon: Icon, label, href, isRoute }) {
  if (isRoute) {
    return (
      <motion.div whileHover={{ scale: 1.05 }}>
        <Link
          to={href}
          className="flex items-center gap-2 text-white/80 hover:text-white transition group"
        >
          <Icon size={18} className="group-hover:text-blue-400 transition" />
          <span>{label}</span>
        </Link>
      </motion.div>
    );
  }
  return (
    <motion.a
      href={href}
      whileHover={{ scale: 1.05 }}
      className="flex items-center gap-2 text-white/80 hover:text-white transition group"
    >
      <Icon size={18} className="group-hover:text-blue-400 transition" />
      <span>{label}</span>
    </motion.a>
  );
}

function MobileNavLink({ icon: Icon, label, isRoute, href }) {
  if (isRoute) {
    return (
      <motion.div whileHover={{ x: 4 }}>
        <Link
          to={href}
          className="flex items-center gap-3 text-white/80 hover:text-white transition w-full px-4 py-2 rounded-lg hover:bg-white/5"
        >
          <Icon size={18} />
          <span>{label}</span>
        </Link>
      </motion.div>
    );
  }
  return (
    <motion.button
      whileHover={{ x: 4 }}
      className="flex items-center gap-3 text-white/80 hover:text-white transition w-full px-4 py-2 rounded-lg hover:bg-white/5"
    >
      <Icon size={18} />
      <span>{label}</span>
    </motion.button>
  );
}
