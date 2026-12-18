import { useEffect, useRef } from "react";
import { useLocation, useNavigate } from "react-router-dom";
import "./Results.css";

const Results = () => {
  const navigate = useNavigate();
  const location = useLocation();

  const hasQuizState = Boolean(location.state);
  const isLoggedIn = Boolean(localStorage.getItem("token"));
  const savedResultRef = useRef(false);

  const {
    topic = "Water Conservation",
    score = 4,
    total = 5,
    questions = [],
    userAnswers = {},
  } = location.state || {};

  const percentage =
    location.state?.percentage ?? (total > 0 ? Math.round((score / total) * 100) : 0);

  useEffect(() => {
    const token = localStorage.getItem("token");
    if (!token || !hasQuizState || total <= 0 || savedResultRef.current) {
      return;
    }

    savedResultRef.current = true;
    async function autoSaveResult() {
      try {
        await fetch("/api/history/save", {
          method: "POST",
          headers: {
            "Content-Type": "application/json",
            Authorization: `Bearer ${token}`,
          },
          body: JSON.stringify({
            topic,
            score,
            total,
            percentage,
          }),
        });
      } catch (err) {
        console.error("Failed to auto-save quiz result:", err);
      }
    }
    autoSaveResult();
  }, [hasQuizState, topic, score, total, percentage]);

  // Positive message based on percentage
  const getPositiveMessage = (pct) => {
    if (pct >= 100) return "Perfect score! Outstanding! 🌿";
    if (pct >= 80) return "Outstanding job! 🌱";
    if (pct >= 60) return "Good job! 🌿";
    if (pct >= 40) return "Nice effort! 🍃";
    return "Keep growing! 🌱";
  };

  // Identify incorrect answers while preserving original question indices
  const missedQuestions = questions
    .map((q, idx) => ({ ...q, originalIndex: idx }))
    .filter((q) => {
      const selected = userAnswers[q.originalIndex];
      return selected !== q.correctAnswer;
    });

  // Generate subtopic performance breakdown
  const calculatePerformance = () => {
    if (!questions || questions.length === 0) {
      return [
        { label: "Core Concepts", percent: percentage },
        { label: "Practical Solutions", percent: Math.min(100, percentage + 10) },
        { label: "Global Impact", percent: Math.max(40, percentage - 10) },
      ];
    }

    const subtopicMap = {};
    questions.forEach((q, idx) => {
      const st = q.subtopic || "General Knowledge";
      if (!subtopicMap[st]) {
        subtopicMap[st] = { total: 0, correct: 0 };
      }
      subtopicMap[st].total += 1;
      const userSelected = userAnswers[idx];
      if (userSelected === q.correctAnswer) {
        subtopicMap[st].correct += 1;
      }
    });

    const breakdown = Object.entries(subtopicMap).map(([name, stat]) => ({
      label: name,
      percent: Math.round((stat.correct / stat.total) * 100),
    }));

    return breakdown.length > 0
      ? breakdown
      : [{ label: topic, percent: percentage }];
  };

  const performanceBreakdown = calculatePerformance();

  // Generate AI-style feedback string
  const getAiFeedback = () => {
    if (percentage >= 80) {
      return `You demonstrated strong mastery in ${topic}! You showed high accuracy across practical conservation strategies and core principles. Keep challenging yourself with advanced environmental topics.`;
    } else if (percentage >= 60) {
      return `You performed well on ${topic}, showing solid awareness of key practices. You may want to explore foundational concepts and global ecological impacts further to reach top mastery.`;
    } else {
      return `Great start exploring ${topic}! You caught some important fundamentals, but spending a bit more time studying core definitions and practical solutions will boost your confidence.`;
    }
  };

  // Recommend next quiz based on topic
  const getRecommendedNext = () => {
    const recommendations = {
      "Water Conservation": "Water Scarcity & Groundwater",
      "Climate Change": "Renewable Energy & Solutions",
      "Biodiversity": "Ecosystem Protection",
      "Renewable Energy": "Solar & Wind Innovation",
      "Waste Management": "Circular Economy & Plastic Reduction",
    };
    return recommendations[topic] || "Sustainable Living Practices";
  };

  const recommendedQuiz = getRecommendedNext();

  return (
    <div className="results-page">

      {/* Hero Section */}
      <main className="hero">
        <div className="hero-content">
          <div className="ai-badge">✦ QUIZ COMPLETE</div>

          <div className="results-card">
            {/* Header / Score Display */}
            <div className="results-header">
              <span className="results-topic">{topic}</span>
              <h1 className="score-title">
                {score} <span className="score-total">/ {total}</span>
              </h1>
              <div className="score-percentage-badge">{percentage}% Score</div>
              <h2 className="positive-msg">{getPositiveMessage(percentage)}</h2>
            </div>

            {/* Performance Breakdown */}
            <div className="section-block">
              <h3 className="section-heading">Your Performance</h3>
              <div className="breakdown-list">
                {performanceBreakdown.map((item, idx) => (
                  <div className="breakdown-item" key={idx}>
                    <div className="breakdown-info">
                      <span className="breakdown-label">{item.label}</span>
                      <span className="breakdown-val">{item.percent}%</span>
                    </div>
                    <div className="breakdown-track">
                      <div
                        className="breakdown-fill"
                        style={{ width: `${item.percent}%` }}
                      ></div>
                    </div>
                  </div>
                ))}
              </div>
            </div>

            {/* Review Incorrect Answers (Only shown if user has wrong answers) */}
            {missedQuestions.length > 0 && (
              <div className="section-block missed-questions-block">
                <h3 className="section-heading missed-heading">
                  <span>Review Correct Answers ({missedQuestions.length} missed)</span>
                </h3>
                <div className="missed-list">
                  {missedQuestions.map((q) => {
                    const actualIndex = q.originalIndex;
                    const userSelected = userAnswers[actualIndex] || "No answer selected";
                    return (
                      <div className="missed-item" key={q.id || actualIndex}>
                        <h4 className="missed-question-title">
                          Q{actualIndex + 1}: {q.question}
                        </h4>
                        <div className="missed-answers-comparison">
                          <div className="answer-line user-wrong">
                            <span className="badge-wrong">❌ Your Answer:</span>
                            <span className="answer-text">{userSelected}</span>
                          </div>
                          <div className="answer-line correct-right">
                            <span className="badge-correct">✓ Correct Answer:</span>
                            <span className="answer-text">{q.correctAnswer}</span>
                          </div>
                        </div>
                        {q.explanation && (
                          <p className="missed-explanation">
                            <strong>Explanation:</strong> {q.explanation}
                          </p>
                        )}
                      </div>
                    );
                  })}
                </div>
              </div>
            )}

            {/* AI Learning Feedback */}
            <div className="section-block ai-feedback-block">
              <h3 className="section-heading">
                <span>✦</span> AI Learning Feedback
              </h3>
              <p className="ai-feedback-quote">"{getAiFeedback()}"</p>
            </div>

            {/* Recommended Next Quiz */}
            <div className="section-block recommendation-block">
              <h3 className="section-heading">Recommended Next Quiz</h3>
              <div className="rec-card">
                <div>
                  <h4 className="rec-title">"{recommendedQuiz}"</h4>
                  <span className="rec-difficulty">Difficulty: Beginner</span>
                </div>
                <button
                  className="generate-btn rec-btn"
                  onClick={() =>
                    navigate("/quiz", {
                      state: { topic: recommendedQuiz },
                    })
                  }
                >
                  Take Recommended Quiz →
                </button>
              </div>
            </div>

            {/* Guest -> Signup CTA Box (or Dashboard CTA for logged in) */}
            {isLoggedIn ? (
              <div className="signup-cta-card">
                <div className="cta-header">
                  <h3>Great progress!</h3>
                  <p>Your score has been saved to your account history.</p>
                </div>

                <div className="cta-actions">
                  <button
                    className="generate-btn cta-primary"
                    onClick={() => navigate("/dashboard")}
                  >
                    View Dashboard →
                  </button>
                  <button
                    className="another-btn cta-secondary"
                    onClick={() => navigate("/random")}
                  >
                    Take Another Quiz
                  </button>
                </div>
              </div>
            ) : (
              <div className="signup-cta-card">
                <div className="cta-header">
                  <h3>Want to keep improving?</h3>
                  <p>Create a free EcoQuizAI account to:</p>
                </div>

                <ul className="cta-benefits">
                  <li><span className="check">✓</span> Save your quiz history</li>
                  <li><span className="check">✓</span> Track your environmental knowledge</li>
                  <li><span className="check">✓</span> Identify weak topics</li>
                  <li><span className="check">✓</span> Get personalized quizzes</li>
                  <li><span className="check">✓</span> Monitor your progress</li>
                </ul>

                <div className="cta-actions">
                  <button
                    className="generate-btn cta-primary"
                    onClick={() => navigate("/signup")}
                  >
                    Create Free Account
                  </button>
                  <button
                    className="another-btn cta-secondary"
                    onClick={() => navigate("/random")}
                  >
                    Take Another Quiz
                  </button>
                </div>
              </div>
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

export default Results;
