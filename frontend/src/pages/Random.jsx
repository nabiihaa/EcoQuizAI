import { useState } from "react";
import { useNavigate } from "react-router-dom";
import "./Random.css";

const topics = [
  "Climate Change",
  "Renewable Energy",
  "Biodiversity",
  "Ocean Pollution",
  "Waste Management",
  "Water Conservation",
  "Air Pollution",
  "Sustainable Living",
  "Deforestation",
  "Plastic Pollution",
];

const Random = () => {
  const navigate = useNavigate();
  const [topic, setTopic] = useState("");

  const generateTopic = () => {
    const randomTopic =
      topics[Math.floor(Math.random() * topics.length)];

    setTopic(randomTopic);
  };

  const startQuiz = () => {
    navigate("/quiz", {
      state: {
        topic: topic,
        targetAudience: "teens",
        difficulty: "beginner",
      },
    });
  };

  const isLoggedIn = Boolean(localStorage.getItem("token"));

  return (
    <div className="random-page">

      {/* Navbar for Guests Only */}
      {!isLoggedIn && (
        <nav className="navbar">
          <div className="logo" onClick={() => navigate("/")} style={{ cursor: "pointer" }}>
            EcoQuiz<span>AI</span>
          </div>

          <div className="nav-buttons">
            <button
              className="login-btn"
              onClick={() => navigate("/login")}
            >
              Login
            </button>

            <button
              className="signup-btn"
              onClick={() => navigate("/signup")}
            >
              Sign Up
            </button>
          </div>
        </nav>
      )}

      {/* Hero Section */}
      <main className="hero">

        <div className="hero-content">

          <div className="ai-badge">
            ✦ Powered by Generative AI
          </div>

          <h1>
            Let EcoQuizAI choose
            <br />
            <span>your next topic.</span>
          </h1>

          <p className="hero-description">
            Get a random environmental topic and test your knowledge.
          </p>

          {/* Random Quiz Card */}
          <div className="random-quiz-card">

            <div className="dice">🎲</div>

            {!topic ? (
              <>
                <h2>Ready for a surprise?</h2>

                <p>
                  Generate a random environmental topic.
                </p>

                <button
                  className="generate-btn"
                  onClick={generateTopic}
                >
                  Generate Random Topic
                </button>
              </>
            ) : (
              <>
                <p className="topic-label">
                  Your random topic is
                </p>

                <h2 className="topic-name">
                  {topic}
                </h2>

                <div className="topic-buttons">
                  <button
                    className="generate-btn"
                    onClick={startQuiz}
                  >
                    Start Quiz →
                  </button>

                  <button
                    className="another-btn"
                    onClick={generateTopic}
                  >
                    Generate Another
                  </button>
                </div>
              </>
            )}

          </div>

        </div>

        {/* Nature Decorations */}
        <div className="nature-decoration">
          <div className="sun"></div>

          <div className="hill hill-one"></div>
          <div className="hill hill-two"></div>

          <div className="leaf leaf-one">🌿</div>
          <div className="leaf leaf-two">🍃</div>
        </div>

      </main>

    </div>
  );
};

export default Random;