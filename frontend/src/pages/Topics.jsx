import { useState } from "react";
import { useNavigate } from "react-router-dom";
import "./Topics.css";

const CATALOG_TOPICS = [
  {
    id: "water-conservation",
    name: "Water Conservation",
    category: "Solutions & Energy",
    icon: "💧",
    difficulty: "Beginner",
    questionsCount: 5,
    description: "Learn practical methods to prevent water waste, understand virtual water, and tackle water scarcity.",
    tags: ["Household Conservation", "Water Scarcity", "Rainwater Harvesting"],
  },
  {
    id: "climate-change",
    name: "Climate Change",
    category: "Global Impact",
    icon: "🌡️",
    difficulty: "Beginner",
    questionsCount: 5,
    description: "Explore the greenhouse effect, rising global sea levels, carbon footprints, and climate mitigation.",
    tags: ["Greenhouse Gases", "Sea Level Rise", "Carbon Footprint"],
  },
  {
    id: "biodiversity",
    name: "Biodiversity",
    category: "Ecosystems & Nature",
    icon: "🌿",
    difficulty: "Intermediate",
    questionsCount: 5,
    description: "Discover ecosystem diversity, pollinators, endangered species protection, and natural habitat reserves.",
    tags: ["Ecosystems", "Pollinators", "Endangered Species"],
  },
  {
    id: "renewable-energy",
    name: "Renewable Energy",
    category: "Solutions & Energy",
    icon: "⚡",
    difficulty: "Beginner",
    questionsCount: 5,
    description: "Understand clean energy sources like solar photovoltaic, wind turbines, geothermal, and hydroelectric power.",
    tags: ["Solar Power", "Wind Turbines", "Geothermal Energy"],
  },
  {
    id: "waste-management",
    name: "Waste Management",
    category: "Solutions & Energy",
    icon: "♻️",
    difficulty: "Beginner",
    questionsCount: 5,
    description: "Master the 3 R's (Reduce, Reuse, Recycle), organic composting, e-waste hazards, and plastic reduction.",
    tags: ["3 R's", "Composting", "E-Waste Hazards"],
  },
  {
    id: "ocean-pollution",
    name: "Ocean Pollution",
    category: "Global Impact",
    icon: "🐠",
    difficulty: "Intermediate",
    questionsCount: 5,
    description: "Examine ocean acidification, plastic gyres, coral bleaching, and marine habitat conservation.",
    tags: ["Marine Life", "Coral Reefs", "Plastic Gyres"],
  },
  {
    id: "air-pollution",
    name: "Air Pollution",
    category: "Global Impact",
    icon: "💨",
    difficulty: "Intermediate",
    questionsCount: 5,
    description: "Investigate smog, particulate matter (PM2.5), industrial emissions, and urban air quality solutions.",
    tags: ["PM2.5", "Smog Reduction", "Air Quality"],
  },
  {
    id: "sustainable-living",
    name: "Sustainable Living",
    category: "Solutions & Energy",
    icon: "🏡",
    difficulty: "Beginner",
    questionsCount: 5,
    description: "Discover eco-friendly daily habits, zero-waste lifestyle tips, sustainable shopping, and energy saving.",
    tags: ["Zero Waste", "Eco Habits", "Energy Saving"],
  },
  {
    id: "deforestation",
    name: "Deforestation",
    category: "Ecosystems & Nature",
    icon: "🌲",
    difficulty: "Intermediate",
    questionsCount: 5,
    description: "Learn about tropical rainforest destruction, canopy protection, soil erosion, and global reforestation.",
    tags: ["Rainforests", "Reforestation", "Canopy Protection"],
  },
];

const CATEGORIES = ["All Topics", "Solutions & Energy", "Global Impact", "Ecosystems & Nature"];

const Topics = () => {
  const navigate = useNavigate();

  const [searchQuery, setSearchQuery] = useState("");
  const [selectedCategory, setSelectedCategory] = useState("All Topics");

  const isLoggedIn = Boolean(localStorage.getItem("token"));

  const filteredTopics = CATALOG_TOPICS.filter((t) => {
    const matchesCategory =
      selectedCategory === "All Topics" || t.category === selectedCategory;
    const matchesSearch =
      t.name.toLowerCase().includes(searchQuery.toLowerCase()) ||
      t.description.toLowerCase().includes(searchQuery.toLowerCase()) ||
      t.tags.some((tag) => tag.toLowerCase().includes(searchQuery.toLowerCase()));

    return matchesCategory && matchesSearch;
  });

  const handleStartQuiz = (topic) => {
    navigate("/quiz", {
      state: {
        topic: topic.name,
        difficulty: topic.difficulty.toLowerCase(),
        questionCount: topic.questionsCount,
      },
    });
  };

  return (
    <div className="topics-page">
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
          <div className="ai-badge">✦ Environmental Catalog</div>

          <div className="topics-container">
            {/* Header */}
            <div className="topics-header">
              <h1>Explore Environmental Topics</h1>
              <p>Select any category below to test your knowledge and learn something new.</p>
            </div>

            {/* Filter Bar & Search */}
            <div className="topics-filter-bar">
              <div className="search-input-box">
                <span className="search-icon">🔍</span>
                <input
                  type="text"
                  placeholder="Search topics, tags, or concepts..."
                  value={searchQuery}
                  onChange={(e) => setSearchQuery(e.target.value)}
                />
              </div>

              <div className="category-pills">
                {CATEGORIES.map((cat) => (
                  <button
                    key={cat}
                    className={`pill-btn ${selectedCategory === cat ? "active" : ""}`}
                    onClick={() => setSelectedCategory(cat)}
                  >
                    {cat}
                  </button>
                ))}
              </div>
            </div>

            {/* Topics Cards Grid */}
            {filteredTopics.length > 0 ? (
              <div className="catalog-grid">
                {filteredTopics.map((topic) => (
                  <div className="catalog-card" key={topic.id}>
                    <div className="catalog-card-header">
                      <span className="catalog-icon">{topic.icon}</span>
                      <span className="catalog-difficulty">{topic.difficulty}</span>
                    </div>

                    <h3 className="catalog-title">{topic.name}</h3>
                    <p className="catalog-desc">{topic.description}</p>

                    <div className="catalog-tags">
                      {topic.tags.map((tag, idx) => (
                        <span key={idx} className="tag-chip">
                          #{tag}
                        </span>
                      ))}
                    </div>

                    <div className="catalog-card-footer">
                      <span className="questions-count-badge">
                        {topic.questionsCount} Questions
                      </span>
                      <button
                        className="generate-btn start-catalog-btn"
                        onClick={() => handleStartQuiz(topic)}
                      >
                        Start Quiz →
                      </button>
                    </div>
                  </div>
                ))}
              </div>
            ) : (
              <div className="empty-catalog-box">
                <p>No environmental topics match your search query.</p>
                <button
                  className="another-btn"
                  onClick={() => {
                    setSearchQuery("");
                    setSelectedCategory("All Topics");
                  }}
                >
                  Clear Filters
                </button>
              </div>
            )}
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

export default Topics;
