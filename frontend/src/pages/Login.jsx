import { useState } from "react";
import { useNavigate } from "react-router-dom";
import "./Login.css";

const Login = () => {
  const navigate = useNavigate();

  const [email, setEmail] = useState("");
  const [password, setPassword] = useState("");
  const [remember, setRemember] = useState(false);

  const [error, setError] = useState("");
  const [loading, setLoading] = useState(false);

  const handleLogin = async (e) => {
    e.preventDefault();
    setError("");

    if (!email || !password) {
      setError("Please enter both email and password.");
      return;
    }

    setLoading(true);

    try {
      const response = await fetch("/api/auth/login", {
        method: "POST",
        headers: {
          "Content-Type": "application/json",
        },
        body: JSON.stringify({
          email: email.trim(),
          password: password,
        }),
      });

      const data = await response.json();

      if (!response.ok) {
        setError(data.detail || "Invalid email or password.");
        setLoading(false);
        return;
      }

      if (data.access_token) {
        localStorage.setItem("token", data.access_token);
        localStorage.setItem("user", JSON.stringify(data.user));
      }

      navigate("/dashboard");
    } catch (err) {
      setError("Could not connect to authentication server.");
    } finally {
      setLoading(false);
    }
  };

  return (
    <div className="login-page">
      {/* Back Button */}
      <button
        className="back-button"
        onClick={() => navigate("/")}
        aria-label="Go back"
      >
        ←
      </button>

      {/* Nature Background */}
      <div className="nature-decoration">
        <div className="sun"></div>
        <div className="cloud cloud-one"></div>
        <div className="cloud cloud-two"></div>
        <div className="hill hill-one"></div>
        <div className="hill hill-two"></div>
        <div className="tree tree-one">
          <div className="tree-top"></div>
          <div className="tree-trunk"></div>
        </div>
        <div className="tree tree-two">
          <div className="tree-top"></div>
          <div className="tree-trunk"></div>
        </div>
        <div className="river"></div>
        <div className="leaf leaf-one">🌿</div>
        <div className="leaf leaf-two">🍃</div>
        <div className="leaf leaf-three">🌱</div>
      </div>

      {/* Dark overlay */}
      <div className="background-overlay"></div>

      {/* Login Card */}
      <div className="login-container">
        <div className="login-card">
          {/* Logo */}
          <div className="login-logo">
            EcoQuiz<span>AI</span>
          </div>

          <p className="login-subtitle">Welcome back</p>
          <h1>Log in to your account</h1>
          <p className="login-description">
            Continue your journey towards environmental awareness.
          </p>

          {/* Alert */}
          {error && <div className="auth-alert alert-error">❌ {error}</div>}

          {/* Login Form */}
          <form className="login-form" onSubmit={handleLogin}>
            <div className="input-group">
              <label htmlFor="email">Email</label>
              <input
                id="email"
                type="text"
                placeholder="Enter your email"
                value={email}
                onChange={(e) => setEmail(e.target.value)}
                required
              />
            </div>

            <div className="input-group">
              <div className="password-label">
                <label htmlFor="password">Password</label>
                <button type="button" className="forgot-password">
                  Forgot password?
                </button>
              </div>
              <input
                id="password"
                type="password"
                placeholder="Enter your password"
                value={password}
                onChange={(e) => setPassword(e.target.value)}
                required
              />
            </div>

            <div className="remember-row">
              <label className="remember-me">
                <input
                  type="checkbox"
                  checked={remember}
                  onChange={(e) => setRemember(e.target.checked)}
                />
                <span>Remember me</span>
              </label>
            </div>

            <button type="submit" className="login-submit" disabled={loading}>
              {loading ? "Logging In..." : "Log In"}
              <span>→</span>
            </button>
          </form>

          {/* Sign Up Link */}
          <p className="signup-text">
            Don't have an account?{" "}
            <button className="signup-link" onClick={() => navigate("/signup")}>
              Sign up
            </button>
          </p>
        </div>
      </div>
    </div>
  );
};

export default Login;