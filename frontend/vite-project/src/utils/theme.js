// utils/theme.js
export const getTheme = () => {
  try {
    return localStorage.getItem("theme") || "dark";
  } catch {
    return "dark";
  }
};

export const setTheme = (theme) => {
  try {
    localStorage.setItem("theme", theme);
    applyTheme(theme);
  } catch {
    // fallback
  }
};

export const toggleTheme = () => {
  const current = getTheme();
  const newTheme = current === "light" ? "dark" : "light";
  setTheme(newTheme);
  return newTheme;
};

export const applyTheme = (theme) => {
  const root = document.documentElement;
  if (theme === "dark") {
    root.classList.add("dark-mode");
  } else {
    root.classList.remove("dark-mode");
  }
};