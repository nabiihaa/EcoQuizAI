import { useState, useEffect } from "react";
import { useLocation, useNavigate } from "react-router-dom";
import { fetchQuiz } from "../services/api";
import "./Quiz.css";

const Quiz = () => {
  const navigate = useNavigate();
  const location = useLocation();

  const requestedTopic = location.state?.topic || "Water Conservation";
  const requestedDifficulty = location.state?.difficulty || "beginner";
  const requestedCount = location.state?.questionCount || 5;
  const requestedGoal = location.state?.learningGoal || "General Awareness";
  const requestedAudience = location.state?.targetAudience || "teens";

  const [quizData, setQuizData] = useState(null);
  const [loading, setLoading] = useState(true);
  const [currentIndex, setCurrentIndex] = useState(0);
  const [userAnswers, setUserAnswers] = useState({});

  const isLoggedIn = Boolean(localStorage.getItem("token"));

  useEffect(() => {
    let isMounted = true;
    async function loadQuiz() {
      setLoading(true);
      const data = await fetchQuiz(
        requestedTopic,
        requestedDifficulty,
        requestedCount,
        requestedGoal,
        requestedAudience
      );
      if (isMounted) {
        setQuizData(data);
        setLoading(false);
      }
    }
    loadQuiz();
    return () => {
      isMounted = false;
    };
  }, [requestedTopic, requestedDifficulty, requestedCount, requestedGoal, requestedAudience]);

  const questions = quizData?.questions || [];
  const currentQuestion = questions[currentIndex];
  const totalQuestions = questions.length;
  const progressPercent = totalQuestions > 0 ? Math.round(((currentIndex + 1) / totalQuestions) * 100) : 0;
  const isCurrentAnswered = Boolean(userAnswers[currentIndex]);

  const handleSelectOption = (option) => {
    setUserAnswers((prev) => ({
      ...prev,
      [currentIndex]: option,
    }));
  };

  const handleNext = () => {
    if (!isCurrentAnswered) return;
    if (currentIndex < totalQuestions - 1) {
      setCurrentIndex((prev) => prev + 1);
    } else {
      handleSubmitQuiz();
    }
  };

  const handlePrev = () => {
    if (currentIndex > 0) {
      setCurrentIndex((prev) => prev - 1);
    }
  };

  const handleSubmitQuiz = () => {
    let score = 0;
    questions.forEach((q, idx) => {
      const selected = userAnswers[idx];
      if (selected && selected === q.correctAnswer) {
        score += 1;
      }
    });

    const percentage = totalQuestions > 0 ? Math.round((score / totalQuestions) * 100) : 0;

    navigate("/results", {
      state: {
        topic: quizData?.topic || requestedTopic,
        score,
        total: totalQuestions,
        percentage,
        userAnswers,
        questions,
      },
    });
  };

  return (
    <div className="quiz-page">
      {/* Top Navbar for Guests Only */}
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

      {/* Main Hero Section */}
      <main className="hero">
        <div className="hero-content">
          <div className="ai-badge">✦ Powered by Generative AI</div>

          {loading ? (
            <div className="quiz-card loading-card">
              <div className="spinner">🌿</div>
              <h2>Preparing your quiz...</h2>
              <p>Gathering questions on {requestedTopic}</p>
            </div>
          ) : quizData?.error ? (
            <div className="quiz-card">
              <h2>Unable to Generate Quiz</h2>
              <p style={{ color: "#b91c1c", margin: "12px 0 20px", lineHeight: 1.5 }}>
                {quizData.error}
              </p>
              <button className="generate-btn" onClick={() => navigate("/create")}>
                ← Back to Customize Quiz
              </button>
            </div>
          ) : currentQuestion ? (
            <div className="quiz-card">
              {/* Header Info */}
              <div className="quiz-header">
                <span className="topic-badge">{quizData?.topic || requestedTopic}</span>
                <span className="question-counter">
                  Question {currentIndex + 1} of {totalQuestions}
                </span>
              </div>

              {/* Progress Bar */}
              <div className="progress-bar-container">
                <div className="progress-bar-fill" style={{ width: `${progressPercent}%` }}></div>
                <span className="progress-text">{progressPercent}%</span>
              </div>

              {/* Question Text */}
              <h2 className="question-text">{currentQuestion.question}</h2>

              {/* Answer Options */}
              <div className="options-grid">
                {currentQuestion.options.map((option, idx) => {
                  const isSelected = userAnswers[currentIndex] === option;
                  return (
                    <button
                      key={idx}
                      className={`option-card ${isSelected ? "selected" : ""}`}
                      onClick={() => handleSelectOption(option)}
                      type="button"
                    >
                      <span className="radio-circle">{isSelected ? "●" : "○"}</span>
                      <span className="option-text">{option}</span>
                    </button>
                  );
                })}
              </div>

              {/* Navigation Controls */}
              <div className="quiz-footer-nav">
                <button
                  className="nav-btn prev-btn"
                  onClick={handlePrev}
                  disabled={currentIndex === 0}
                  type="button"
                >
                  ← Previous
                </button>

                <div className="next-btn-container">
                  <button
                    className="nav-btn next-btn"
                    onClick={handleNext}
                    disabled={!isCurrentAnswered}
                    type="button"
                  >
                    {currentIndex === totalQuestions - 1 ? "Submit Quiz →" : "Next →"}
                  </button>
                </div>
              </div>
            </div>
          ) : (
            <div className="quiz-card">
              <h2>No questions available.</h2>
              <button className="generate-btn" onClick={() => navigate("/create")}>
                Try Another Topic
              </button>
            </div>
          )}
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

export default Quiz;
