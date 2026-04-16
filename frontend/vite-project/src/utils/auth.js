// utils/auth.js
const AUTH_KEY = "auth";
const USER_KEY = "user";

const safeParse = (value) => {
  try {
    return value ? JSON.parse(value) : null;
  } catch {
    return null;
  }
};

export const getUser = () => {
  return safeParse(localStorage.getItem(USER_KEY));
};

export const signup = ({ name, email, password }) => {
  const existing = getUser();
  if (existing) {
    return { success: false, error: "User already exists. Please login." };
  }

  localStorage.setItem(USER_KEY, JSON.stringify({ name, email, password }));
  return { success: true };
};

export const login = (email, password) => {
  const stored = getUser();
  if (!stored) {
    return { success: false, error: "No registered user found. Please sign up." };
  }

  if (stored.email !== email || stored.password !== password) {
    return { success: false, error: "Invalid credentials" };
  }

  const authData = {
    isAuthenticated: true,
    currentUser: { name: stored.name, email: stored.email }
  };
  localStorage.setItem(AUTH_KEY, JSON.stringify(authData));
  return { success: true };
};

export const logout = () => {
  localStorage.removeItem(AUTH_KEY);
};

export const getAuth = () => {
  return safeParse(localStorage.getItem(AUTH_KEY));
};

export const isAuthenticated = () => {
  const auth = getAuth();
  return Boolean(auth && auth.isAuthenticated);
};