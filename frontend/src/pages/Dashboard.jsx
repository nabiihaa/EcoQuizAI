import { useState, useEffect } from "react";
import { useNavigate } from "react-router-dom";
import {
  ArrowRight,
  Award,
  BarChart3,
  Leaf,
  Lock,
  ShieldCheck,
  Sparkles,
  Target,
  Trophy,
} from "lucide-react";
import "./Dashboard.css";

const Dashboard = () => {
  const navigate = useNavigate();

  const [user, setUser] = useState(null);
  const [stats, setStats] = useState(null);
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    const token = localStorage.getItem("token");
    const storedUser = localStorage.getItem("user");

    if (!token) {
      navigate("/login");
      return;
    }

    if (storedUser) {
      try {
        setUser(JSON.parse(storedUser));
      } catch (e) {
        console.error(e);
      }
    }

    async function fetchDashboardData() {
      try {
        const response = await fetch("/api/history/dashboard", {
          headers: {
            Authorization: `Bearer ${token}`,
          },
        });

        if (response.status === 401) {
          localStorage.removeItem("token");
          localStorage.removeItem("user");
          navigate("/login");
          return;
        }

        if (response.ok) {
          const data = await response.json();
          setStats(data);
        }
      } catch (err) {
        console.error("Error fetching dashboard statistics:", err);
      } finally {
        setLoading(false);
      }
    }

    fetchDashboardData();
  }, [navigate]);

  const handleLogout = () => {
    localStorage.removeItem("token");
    localStorage.removeItem("user");
    navigate("/");
  };

  const handlePracticeWeakTopic = () => {
    const topicToPractice = stats?.weakest_topic?.topic;
    if (!topicToPractice) return;
    navigate("/quiz", {
      state: { topic: topicToPractice },
    });
  };

  const statCards = [
    {
      icon: Trophy,
      value: stats?.quizzes_taken || 0,
      label: "Quizzes Taken",
    },
    {
      icon: BarChart3,
      value: `${stats?.average_score || 0}%`,
      label: "Average Score",
    },
    {
      icon: Leaf,
      value: stats?.topics_explored || 0,
      label: "Topics Explored",
    },
  ];

  const badgeIconMap = {
    "🏆": Trophy,
    "🌿": Leaf,
    "🎯": Target,
    "⚡": Sparkles,
    "💡": Sparkles,
    "📚": Award,
    "✅": ShieldCheck,
    "🔒": Lock,
  };

  const formatDate = (isoString) => {
    if (!isoString) return "";
    const d = new Date(isoString);
    return d.toLocaleDateString("en-US", {
      month: "short",
      day: "numeric",
      year: "numeric",
    });
  };

  return (
    <div className="dashboard-page">
      {/* Main Content */}
      <main className="hero">
        <div className="hero-content">
          <div className="ai-badge">
            <Sparkles size={12} strokeWidth={2} /> Dashboard
          </div>

          <div className="dashboard-container">
            {/* Welcome Banner */}
            <div className="welcome-banner">
              <h1>
                Welcome back, {user?.name || "Learner"}! <Leaf size={24} strokeWidth={2} />
              </h1>
              <p>Ready to test your environmental knowledge today?</p>

              {stats?.weakest_topic && (
                <div className="quick-action-buttons">
                  <button
                    className="action-btn accent-action"
                    onClick={handlePracticeWeakTopic}
                  >
                    <Target size={16} strokeWidth={2} /> Practice {stats.weakest_topic.topic}
                  </button>
                </div>
              )}
            </div>

            {/* Performance Summary Cards */}
            <div className="stats-grid">
              {statCards.map(({ icon: Icon, value, label }) => (
                <div className="stat-card" key={label}>
                  <div className="stat-icon">
                    <Icon size={26} strokeWidth={2.2} />
                  </div>
                  <div className="stat-details">
                    <span className="stat-val">{value}</span>
                    <span className="stat-label">{label}</span>
                  </div>
                </div>
              ))}
            </div>

            {/* Topic Strengths Insights */}
            <div className="insights-row">
              {/* Strongest Topic */}
              <div className="insight-card strong-card">
                <span className="insight-badge">
                  <ShieldCheck size={12} strokeWidth={2} /> Strongest Topic
                </span>
                {stats?.strongest_topic ? (
                  <>
                    <h3 className="insight-title">
                      {stats.strongest_topic.topic}
                    </h3>
                    <span className="insight-score">
                      {stats.strongest_topic.score}% Accuracy
                    </span>
                  </>
                ) : (
                  <>
                    <h3 className="insight-title insight-empty">—</h3>
                    <span className="insight-score insight-empty-score">
                      No quizzes completed yet
                    </span>
                  </>
                )}
              </div>

              {/* Needs Practice */}
              <div className="insight-card practice-card">
                <span className="insight-badge practice">
                  <Target size={12} strokeWidth={2} /> Needs Practice
                </span>
                {stats?.weakest_topic ? (
                  <>
                    <h3 className="insight-title">
                      {stats.weakest_topic.topic}
                    </h3>
                    <button
                      className="practice-link-btn"
                      onClick={handlePracticeWeakTopic}
                    >
                      Practice Weak Topic <ArrowRight size={14} strokeWidth={2} />
                    </button>
                  </>
                ) : (
                  <>
                    <h3 className="insight-title insight-empty">—</h3>
                    <span className="insight-score insight-empty-score">
                      No quizzes completed yet
                    </span>
                  </>
                )}
              </div>
            </div>

            {/* Achievement Badges Section */}
            {stats?.badges && stats.badges.length > 0 && (
              <div className="badges-section">
                <h3 className="section-title">🏆 Achievement Badges</h3>
                <div className="badges-grid">
                  {stats.badges.map((badge) => {
                    const BadgeIcon = badgeIconMap[badge.icon] || Award;

                    return (
                      <div
                        key={badge.id}
                        className={`badge-card ${badge.unlocked ? "unlocked" : "locked"}`}
                      >
                        <div className="badge-icon-box">
                          <BadgeIcon size={20} strokeWidth={2.2} />
                        </div>
                        <div className="badge-info">
                          <div className="badge-title-row">
                            <h4 className="badge-title">{badge.title}</h4>
                            <span
                              className={`badge-status-tag ${
                                badge.unlocked ? "unlocked-tag" : "locked-tag"
                              }`}
                            >
                              {badge.unlocked ? "✓ Unlocked" : "🔒 Locked"}
                            </span>
                          </div>
                          <p className="badge-desc">{badge.description}</p>
                        </div>
                      </div>
                    );
                  })}
                </div>
              </div>
            )}

            {/* Recent Quiz History */}
            <div className="history-section">
              <h3 className="section-title">Recent Quiz History</h3>

              {loading ? (
                <div className="loading-state">Loading your quiz history...</div>
              ) : stats?.recent_quizzes && stats.recent_quizzes.length > 0 ? (
                <div className="history-list">
                  {stats.recent_quizzes.map((item) => (
                    <div className="history-card" key={item.id}>
                      <div className="history-left">
                        <h4 className="history-topic">{item.topic}</h4>
                        <span className="history-date">
                          {formatDate(item.completed_at)}
                        </span>
                      </div>

                      <div className="history-right">
                        <div className="history-score-badge">
                          {item.score} / {item.total} ({item.percentage}%)
                        </div>
                        <div className="history-progress-track">
                          <div
                            className="history-progress-fill"
                            style={{ width: `${item.percentage}%` }}
                          ></div>
                        </div>
                      </div>
                    </div>
                  ))}
                </div>
              ) : (
                <div className="empty-history-card">
                  <p>You haven't taken any quizzes yet!</p>
                  <button
                    className="generate-btn start-first-btn"
                    onClick={() => navigate("/random")}
                  >
                    Take Your First Quiz <ArrowRight size={14} strokeWidth={2} />
                  </button>
                </div>
              )}
            </div>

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

export default Dashboard;
