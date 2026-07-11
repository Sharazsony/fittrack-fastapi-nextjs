"use client";

import { createContext, useState } from "react";
import axios from "axios";
import { useRouter } from "next/navigation";

const API_BASE_URL = process.env.NEXT_PUBLIC_API_URL || "http://localhost:8000";

const defaultAuthValue = {
  user: null,
  login: async () => {},
  signup: async () => {},
  logout: () => {},
};

export const AuthContext = createContext(defaultAuthValue);

export const AuthProvider = ({ children }) => {
  const [user, setUser] = useState(null);
  const router = useRouter();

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
      setUser({ username, token });
      router.push("/");
    } catch (error) {
      throw new Error(error.response?.data?.detail || "Invalid username or password");
    }
  };

  const signup = async (username, password) => {
    try {
      await axios.post(`${API_BASE_URL}/auth/`, {
        username,
        password,
      });
      return true;
    } catch (error) {
      throw new Error(error.response?.data?.detail || "Unable to create user");
    }
  };

  const logout = () => {
    setUser(null);
    localStorage.removeItem("token");
    delete axios.defaults.headers.common["Authorization"];
    router.push("/login");
  };

  return (
    <AuthContext.Provider value={{ user, login, signup, logout }}>
      {children}
    </AuthContext.Provider>
  );
};

export default AuthContext;
