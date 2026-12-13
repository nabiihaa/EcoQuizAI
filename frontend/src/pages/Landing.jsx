import { useNavigate } from "react-router-dom";
import "./Landing.css";

const Landing = () => {
  const navigate = useNavigate();
  return (
    <div className="landing-page">

      {/* Navbar */}
      <nav className="navbar">
        <div className="logo">
          EcoQuiz<span>AI</span>
        </div>

        <div className="nav-buttons">
          <button className="login-btn" onClick={() => navigate("/login")}>
            Login
          </button>
          <button className="signup-btn" onClick={() => navigate("/signup")}>
            Sign Up
          </button>
        </div>
      </nav>


      {/* Hero Section */}
      <main className="hero">

        <div className="hero-content">

          <div className="ai-badge">
            ✦ Powered by Generative AI
          </div>

          <h1>
            Learn about the planet,
            <br />
            <span>one quiz at a time.</span>
          </h1>

          <div className="quiz-option">
            <p>
            <button className="guest-btn" onClick={() => navigate("/random")}>
              Take Quiz Without Signing Up
              <span>→</span>
            </button>
            </p>
          </div>

        </div>

        {/* Decorative nature element */}
        <div className="nature-decoration">
          <div className="sun"></div>

          <div className="hill hill-one"></div>
          <div className="hill hill-two"></div>

          <div className="leaf leaf-one">🌿</div>
          <div className="leaf leaf-two">🍃</div>
        </div>

      </main>


      {/* About Section */}
      <section className="about-section">

        <div className="about-content">

          <p className="section-label">ABOUT ECOQUIZ AI</p>

          <h2>
            Turning curiosity into
            <span> environmental awareness.</span>
          </h2>

          <p>
            EcoQuiz AI uses Generative AI to create engaging environmental
            quizzes based on topics such as climate change, biodiversity,
            pollution, sustainability, and conservation. Learn at your own
            pace while discovering how small changes can make a difference.
          </p>

        </div>

      </section>

    </div>
  );
};

export default Landing;