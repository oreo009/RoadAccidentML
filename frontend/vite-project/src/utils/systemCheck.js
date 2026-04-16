// utils/systemCheck.js
import { getAuth } from "./auth.js";
import { getTheme } from "./theme.js";

export const runSystemCheck = () => {
  console.log("🔍 Running system check...");

  // Check localStorage availability
  try {
    localStorage.setItem("test", "test");
    localStorage.removeItem("test");
    console.log("✅ localStorage working");
  } catch {
    console.log("❌ localStorage unavailable");
    return;
  }

  // Check auth system
  try {
    const auth = getAuth();
    if (auth && typeof auth.isAuthenticated === "boolean" && auth.user) {
      console.log("✅ Auth system OK");
    } else {
      console.log("⚠️ Auth system needs initialization");
    }
  } catch {
    console.log("❌ Auth system error");
  }

  // Check theme system
  try {
    const theme = getTheme();
    if (theme === "light" || theme === "dark") {
      console.log("✅ Theme system OK");
    } else {
      console.log("⚠️ Theme system invalid value");
    }
  } catch {
    console.log("❌ Theme system error");
  }

  console.log("🎯 System check complete");
};