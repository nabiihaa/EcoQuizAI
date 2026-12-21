import { useEffect, useRef, useState } from "react";
import { useNavigate } from "react-router-dom";
import "./Signup.css";

const Signup = () => {
  const navigate = useNavigate();

  const [name, setName] = useState("");
  const [email, setEmail] = useState("");
  const [password, setPassword] = useState("");
  const [confirmPassword, setConfirmPassword] = useState("");

  const [error, setError] = useState("");
  const [success, setSuccess] = useState("");
  const [loading, setLoading] = useState(false);
  const redirectTimerRef = useRef(null);

  useEffect(() => {
    return () => {
      if (redirectTimerRef.current) {
        clearTimeout(redirectTimerRef.current);
      }
    };
  }, []);

  const handleSignup = async (e) => {
    e.preventDefault();
    setError("");
    setSuccess("");

    if (!name || !email || !password) {
      setError("Please fill in all required fields.");
      return;
    }

    if (password !== confirmPassword) {
      setError("Passwords do not match.");
      return;
    }

    setLoading(true);

    try {
      const response = await fetch("/api/auth/register", {
        method: "POST",
        headers: {
          "Content-Type": "application/json",
        },
        body: JSON.stringify({
          name: name.trim(),
          email: email.trim(),
          password: password,
        }),
      });

      const data = await response.json();

      if (!response.ok) {
        setError(data.detail || "Registration failed. Please check your inputs.");
        setLoading(false);
        return;
      }

      // Store JWT token
      if (data.access_token) {
        localStorage.setItem("token", data.access_token);
        localStorage.setItem("user", JSON.stringify(data.user));
      }

      setSuccess("Account created successfully! Redirecting...");
      redirectTimerRef.current = setTimeout(() => {
        navigate("/dashboard");
      }, 1000);
    } catch {
      setError("Could not connect to authentication server.");
    } finally {
      setLoading(false);
    }
  };

  return (
    <div className="signup-page">
      {/* Back Button */}
      <button
        className="back-button"
        onClick={() => navigate("/")}
        aria-label="Go back"
      >
        ←
      </button>

      {/* Night Nature Background */}
      <div className="night-nature">
        {/* Moon */}
        <div className="moon"></div>

        {/* Stars */}
        <div className="stars">
          <span className="star star-one">✦</span>
          <span className="star star-two">✦</span>
          <span className="star star-three">✧</span>
          <span className="star star-four">✦</span>
          <span className="star star-five">✧</span>
          <span className="star star-six">✦</span>
          <span className="star star-seven">✧</span>
        </div>

        {/* Clouds */}
        <div className="night-cloud cloud-one"></div>
        <div className="night-cloud cloud-two"></div>

        {/* Mountains */}
        <div className="night-hill night-hill-one"></div>
        <div className="night-hill night-hill-two"></div>

        {/* River */}
        <div className="night-river"></div>

        {/* Trees */}
        <div className="night-tree tree-one">
          <div className="night-tree-top"></div>
          <div className="night-tree-trunk"></div>
        </div>

        <div className="night-tree tree-two">
          <div className="night-tree-top"></div>
          <div className="night-tree-trunk"></div>
        </div>

        {/* Leaves */}
        <div className="night-leaf leaf-one">🌿</div>
        <div className="night-leaf leaf-two">🍃</div>
      </div>

      {/* Background Overlay */}
      <div className="night-overlay"></div>

      {/* Signup Container */}
      <div className="signup-container">
        <div className="signup-card">
          {/* Logo */}
          <div className="signup-logo">
            EcoQuiz<span>AI</span>
          </div>

          <p className="signup-subtitle">Start your journey</p>
          <h1>Create your account</h1>
          <p className="signup-description">
            Join EcoQuizAI and start learning about our planet and sustainability.
          </p>

          {/* Feedback messages */}
          {error && <div className="auth-alert alert-error">❌ {error}</div>}
          {success && <div className="auth-alert alert-success">✓ {success}</div>}

          {/* Form */}
          <form className="signup-form" onSubmit={handleSignup}>
            {/* Name */}
            <div className="input-group">
              <label htmlFor="name">Full Name</label>
              <input
                id="name"
                type="text"
                placeholder="Enter your name"
                value={name}
                onChange={(e) => setName(e.target.value)}
                required
              />
            </div>

            {/* Email */}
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

            {/* Password */}
            <div className="input-group">
              <label htmlFor="password">Password</label>
              <input
                id="password"
                type="password"
                placeholder="Must be 8+ chars (upper, lower, num, symbol)"
                value={password}
                onChange={(e) => setPassword(e.target.value)}
                required
              />
            </div>

            {/* Confirm Password */}
            <div className="input-group">
              <label htmlFor="confirm-password">Confirm Password</label>
              <input
                id="confirm-password"
                type="password"
                placeholder="Confirm your password"
                value={confirmPassword}
                onChange={(e) => setConfirmPassword(e.target.value)}
                required
              />
            </div>


            {/* Submit */}
            <button type="submit" className="signup-submit" disabled={loading}>
              {loading ? "Creating Account..." : "Create Account"}
              <span>→</span>
            </button>
          </form>

          {/* Login Link */}
          <p className="login-text">
            Already have an account?{" "}
            <button className="login-link" onClick={() => navigate("/login")}>
              Log in
            </button>
          </p>
        </div>
      </div>
    </div>
  );
};

export default Signup;