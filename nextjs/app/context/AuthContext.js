"use client";

import { createContext, useEffect, useState } from "react";
import axios from "axios";
import { useRouter } from "next/navigation";

const API_BASE_URL = process.env.NEXT_PUBLIC_API_URL || "http://localhost:8000";

const defaultAuthValue = {
  user: null,
  login: async () => {},
  signup: async () => {},
  sendOtp: async () => {},
  verifyOtp: async () => {},
  resendOtp: async () => {},
  logout: () => {},
};

export const AuthContext = createContext(defaultAuthValue);

export const AuthProvider = ({ children }) => {
  const [user, setUser] = useState(() => {
    if (typeof window === "undefined") return null;

    const token = localStorage.getItem("token");
    const storedUsername = localStorage.getItem("username");

    if (!token) return null;
    return { username: storedUsername, token };
  });
  const router = useRouter();

  useEffect(() => {
    const token = localStorage.getItem("token");
    const storedUsername = localStorage.getItem("username");

    if (token) {
      axios.defaults.headers.common["Authorization"] = `Bearer ${token}`;
      setUser({ username: storedUsername, token });
    }
  }, []);

  const login = async (username, password) => {
    try {
      const formData = new URLSearchParams();
      formData.append("username", username);
      formData.append("password", password);

      const response = await axios.post(`${API_BASE_URL}/auth/token`, formData, {
        headers: {
          "Content-Type": "application/x-www-form-urlencoded",
        },
      });

      const token = response.data.access_token;
      axios.defaults.headers.common["Authorization"] = `Bearer ${token}`;
      localStorage.setItem("token", token);
      localStorage.setItem("username", username);
      setUser({ username, token });
      router.push("/");
    } catch (error) {
      throw new Error(error.response?.data?.detail || "Invalid username or password");
    }
  };

  const signup = async (username, password, email) => {
    try {
      await axios.post(`${API_BASE_URL}/auth/`, {
        username,
        password,
        email,
      });
      return true;
    } catch (error) {
      throw new Error(error.response?.data?.detail || "Unable to create user");
    }
  };

  const sendOtp = async (username, password) => {
    try {
      await axios.post(`${API_BASE_URL}/auth/send-otp`, {
        username,
        password,
      });
      return true;
    } catch (error) {
      throw new Error(error.response?.data?.detail || "Unable to send verification code");
    }
  };

  const verifyOtp = async (username, otp) => {
    try {
      const response = await axios.post(`${API_BASE_URL}/auth/verify-otp`, {
        username,
        otp,
      });

      const token = response.data.access_token;
      axios.defaults.headers.common["Authorization"] = `Bearer ${token}`;
      localStorage.setItem("token", token);
      localStorage.setItem("username", username);
      setUser({ username, token });
      router.push("/");
      return true;
    } catch (error) {
      throw new Error(error.response?.data?.detail || "Invalid or expired code");
    }
  };

  const resendOtp = async (username) => {
    try {
      await axios.post(`${API_BASE_URL}/auth/resend-otp`, {
        username,
      });
      return true;
    } catch (error) {
      throw new Error(error.response?.data?.detail || "Unable to resend verification code");
    }
  };

  const logout = () => {
    setUser(null);
    localStorage.removeItem("token");
    localStorage.removeItem("username");
    delete axios.defaults.headers.common["Authorization"];
    router.push("/login");
  };

  return (
    <AuthContext.Provider value={{ user, login, signup, sendOtp, verifyOtp, resendOtp, logout }}>
      {children}
    </AuthContext.Provider>
  );
};

export default AuthContext;
