import { useState } from "react";
import { useNavigate } from "react-router-dom";
import { validateTopic } from "../services/api";
import "./CreateQuiz.css";

const PRESET_TOPICS = [
  { name: "Water Conservation", icon: "💧" },
  { name: "Climate Change", icon: "🌡️" },
  { name: "Biodiversity", icon: "🌿" },
  { name: "Renewable Energy", icon: "⚡" },
  { name: "Waste Management", icon: "♻️" },
  { name: "Ocean Conservation", icon: "🐠" },
  { name: "Air Pollution", icon: "💨" },
  { name: "Sustainable Living", icon: "🏡" },
  { name: "Deforestation", icon: "🌲" },
];

const TARGET_AUDIENCES = [
  { id: "kids", label: "Kids (8–12)", icon: "🌱", hint: "Everyday habits & simple nature" },
  { id: "teens", label: "Teens (13–16)", icon: "🌿", hint: "School science & practical climate" },
  { id: "adults", label: "Adults (16+)", icon: "🌍", hint: "Eco-choices & sustainability" },
];

const DIFFICULTY_LEVELS = [
  { id: "beginner", label: "Beginner", icon: "🌱" },
  { id: "intermediate", label: "Intermediate", icon: "🌿" },
  { id: "advanced", label: "Advanced", icon: "🌳" },
];

const QUESTION_COUNTS = [5, 10, 15, 20];

const CreateQuiz = () => {
  const navigate = useNavigate();

  const [selectedTopic, setSelectedTopic] = useState("Water Conservation");
  const [customTopic, setCustomTopic] = useState("");
  const [targetAudience, setTargetAudience] = useState("teens");
  const [difficulty, setDifficulty] = useState("beginner");
  const [questionCount, setQuestionCount] = useState(5);
  // Learning Goal is permanently fixed to Sustainability
  const learningGoal = "Sustainability";

  const [topicError, setTopicError] = useState("");
  const [validating, setValidating] = useState(false);

  const handleSubmit = async (e) => {
    e.preventDefault();
    setTopicError("");

    const finalTopic = customTopic.trim() || selectedTopic;

    // If user provided a custom topic, strictly validate it
    if (customTopic.trim()) {
      setValidating(true);
      const validation = await validateTopic(customTopic.trim());
      setValidating(false);

      if (!validation.is_valid) {
        setTopicError(
          validation.reason ||
            `'${customTopic.trim()}' is not a recognized environmental or sustainability topic.`
        );
        return;
      }
    }

    navigate("/quiz", {
      state: {
        topic: finalTopic,
        difficulty: difficulty,
        questionCount: questionCount,
        learningGoal: learningGoal,
        targetAudience: targetAudience,
      },
    });
  };

  const isLoggedIn = Boolean(localStorage.getItem("token"));

  return (
    <div className="create-quiz-page">
      {/* Navbar for Guests Only */}
      {!isLoggedIn && (
        <nav className="navbar">
          <div className="logo" onClick={() => navigate("/")} style={{ cursor: "pointer" }}>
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
      )}

      {/* Hero Section */}
      <main className="hero">
        <div className="hero-content">
          <div className="ai-badge">✦ Quiz Generator</div>

          <div className="create-card">
            <div className="create-header">
              <h1>Customize Your Quiz</h1>
              <p>Configure your topic, difficulty, and question count.</p>
            </div>

            <form onSubmit={handleSubmit} className="create-form">
              {/* 1. TOPIC SELECTION */}
              <div className="form-section">
                <label className="section-label">1. Choose or Enter Topic</label>
                <div className="preset-topics-grid">
                  {PRESET_TOPICS.map((item) => {
                    const isSelected = selectedTopic === item.name && !customTopic.trim();
                    return (
                      <button
                        type="button"
                        key={item.name}
                        className={`topic-tile ${isSelected ? "selected" : ""}`}
                        onClick={() => {
                          setSelectedTopic(item.name);
                          setCustomTopic("");
                          setTopicError("");
                        }}
                      >
                        <span className="tile-icon">{item.icon}</span>
                        <span className="tile-name">{item.name}</span>
                      </button>
                    );
                  })}
                </div>

                <div className="custom-topic-input">
                  <input
                    type="text"
                    placeholder="Or type custom environmental topic..."
                    value={customTopic}
                    onChange={(e) => {
                      setCustomTopic(e.target.value);
                      if (topicError) setTopicError("");
                    }}
                  />
                </div>

                {/* Topic Validation Error Alert */}
                {topicError && (
                  <div className="topic-validation-alert">
                    <span className="alert-icon">⚠️</span>
                    <span className="alert-text">{topicError}</span>
                  </div>
                )}
              </div>

              {/* 2. TARGET AGE GROUP */}
              <div className="form-section">
                <label className="section-label">2. Target Age Group</label>
                <div className="audience-grid">
                  {TARGET_AUDIENCES.map((aud) => {
                    const isSelected = targetAudience === aud.id;
                    return (
                      <button
                        type="button"
                        key={aud.id}
                        className={`audience-card ${isSelected ? "selected" : ""}`}
                        onClick={() => setTargetAudience(aud.id)}
                      >
                        <div className="audience-header">
                          <span className="audience-icon">{aud.icon}</span>
                          <span className="audience-label">{aud.label}</span>
                        </div>
                        <span className="audience-hint">{aud.hint}</span>
                      </button>
                    );
                  })}
                </div>
              </div>

              {/* 3. DIFFICULTY LEVEL */}
              <div className="form-section">
                <label className="section-label">3. Select Your Difficulty</label>
                <div className="segmented-selector">
                  {DIFFICULTY_LEVELS.map((lvl) => (
                    <button
                      type="button"
                      key={lvl.id}
                      className={`segment-btn ${difficulty === lvl.id ? "active" : ""}`}
                      onClick={() => setDifficulty(lvl.id)}
                    >
                      <span>{lvl.icon}</span> {lvl.label}
                    </button>
                  ))}
                </div>
              </div>

              {/* 4. QUESTION COUNT */}
              <div className="form-section">
                <label className="section-label">4. Number of Questions</label>
                <div className="segmented-selector">
                  {QUESTION_COUNTS.map((count) => (
                    <button
                      type="button"
                      key={count}
                      className={`segment-btn ${questionCount === count ? "active" : ""}`}
                      onClick={() => setQuestionCount(count)}
                    >
                      {count} Questions
                    </button>
                  ))}
                </div>
              </div>

              {/* 5. LEARNING GOAL (PERMANENTLY SUSTAINABILITY) */}
              <div className="form-section">
                <label className="section-label">5. Learning Focus</label>
                <div className="fixed-goal-card">
                  <div className="fixed-goal-header">
                    <span className="goal-icon">♻️</span>
                    <span className="goal-title">Sustainability</span>
                    <span className="fixed-badge">Default Focus</span>
                  </div>
                  <p className="goal-desc">
                    All quizzes are permanently focused on practical eco-friendly solutions, resource
                    conservation, and sustainable environmental practices.
                  </p>
                </div>
              </div>

              {/* SUBMIT BUTTON */}
              <div className="form-submit-container">
                <button
                  type="submit"
                  className="generate-btn submit-create-btn"
                  disabled={validating}
                >
                  {validating ? "Validating Topic..." : "Generate Custom Quiz →"}
                </button>
              </div>
            </form>
          </div>
        </div>

        {/* Nature Background */}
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

export default CreateQuiz;
