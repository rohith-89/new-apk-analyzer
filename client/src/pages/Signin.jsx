// AuthPages.jsx
import React, { useState } from "react";
import "../AuthPages.css";
import axios from "axios";
import { useNavigate } from "react-router-dom";

const AuthPages = () => {
  const [isLogin, setIsLogin] = useState(true);
  const [formData, setFormData] = useState({ name: "", email: "", password: "" });
  const [message, setMessage] = useState("");

  const navigate = useNavigate();

  const handleChange = (e) => {
    setFormData({ ...formData, [e.target.name]: e.target.value });
  };

  const handleSubmit = async (e) => {
    e.preventDefault();
    setMessage("");
    try {
        if(isLogin) {
            const response = await axios.post("http://localhost:8000/auth/login", {
                email: formData.email,
                password: formData.password
            });
            const { access_token } = response.data;
            localStorage.setItem("token", access_token);
            setMessage("✅ Login successful!");
            navigate("/")
        } else {
            await axios.post("http://localhost:8000/auth/register", {
                name: formData.name,
                email: formData.email,
                password: formData.password
            });
            setMessage("✅ Registration successful! Please login.");
            setIsLogin(true);
        }
     } catch (error) {
            console.error(error);
            setMessage("Login failed");
        }
  };

  return (
    <div className="auth-container">
      <div className="auth-card">
        <div className="auth-header">
          <div className="auth-icon">🔐</div>
          <h2>{isLogin ? "Welcome Back" : "Create Account"}</h2>
          <p>
            {isLogin
              ? "Login to continue your security analysis"
              : "Sign up to start analyzing APKs"}
          </p>
        </div>

        <form onSubmit={handleSubmit}>
          {!isLogin && (
            <div className="auth-field">
              <label>Name</label>
              <input
                type="text"
                name="name"
                placeholder="Enter your name"
                value={formData.name}
                onChange={handleChange}
                required
              />
            </div>
          )}
          <div className="auth-field">
            <label>Email</label>
            <input
              type="email"
              name="email"
              placeholder="Enter your email"
              value={formData.email}
              onChange={handleChange}
              required
            />
          </div>
          <div className="auth-field">
            <label>Password</label>
            <input
              type="password"
              name="password"
              placeholder="Enter your password"
              value={formData.password}
              onChange={handleChange}
              required
            />
          </div>

          <button type="submit" className="auth-btn">
            {isLogin ? "Login" : "Register"}
          </button>
        </form>

        <p className="toggle-text">
          {isLogin ? "Don’t have an account?" : "Already have an account?"}{" "}
          <span onClick={() => setIsLogin(!isLogin)}>
            {isLogin ? "Register here" : "Login here"}
          </span>
        </p>
      </div>
    </div>
  );
};

export default AuthPages;
