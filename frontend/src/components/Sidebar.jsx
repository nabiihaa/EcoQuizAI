import { useState, useEffect } from "react";
import { useNavigate, useLocation } from "react-router-dom";
import {
  LayoutDashboard,
  BookOpenText,
  PencilLine,
  Dice5,
  LogOut,
} from "lucide-react";
import "./Sidebar.css";

const Sidebar = ({ children }) => {
  const navigate = useNavigate();
  const location = useLocation();

  const [user, setUser] = useState(null);
  const [token, setToken] = useState(null);

  useEffect(() => {
    const t = localStorage.getItem("token");
    const u = localStorage.getItem("user");
    setToken(t);
    if (u) {
      try {
        setUser(JSON.parse(u));
      } catch (e) {
        console.error(e);
        setUser(null);
      }
    } else {
      setUser(null);
    }
  }, [location.pathname]);

  const handleLogout = () => {
    localStorage.removeItem("token");
    localStorage.removeItem("user");
    setToken(null);
    setUser(null);
    navigate("/");
  };

  const getInitials = (name) => {
    const trimmed = name?.trim();
    if (!trimmed) return "U";
    return trimmed
      .split(/\s+/)
      .map((n) => n[0])
      .join("")
      .toUpperCase()
      .substring(0, 2);
  };

  // If not logged in, render page content as-is (guest mode)
  if (!token) {
    return <>{children}</>;
  }

  const navItems = [
    { label: "Dashboard", path: "/dashboard", icon: LayoutDashboard },
    { label: "Explore Topics", path: "/topics", icon: BookOpenText },
    { label: "Create Quiz", path: "/create", icon: PencilLine },
    { label: "Surprise Me", path: "/random", icon: Dice5 },
  ];

  return (
    <div className="layout-with-sidebar">
      {/* Sidebar Navigation */}
      <aside className="app-sidebar">
        <div className="sidebar-header" onClick={() => navigate("/dashboard")}>
          <div className="sidebar-logo">
            EcoQuiz<span>AI</span>
          </div>
        </div>

        <nav className="sidebar-menu">
          {navItems.map((item) => {
            const isActive = location.pathname === item.path;
            const Icon = item.icon;

            return (
              <button
                key={item.path}
                className={`sidebar-nav-item ${isActive ? "active" : ""}`}
                onClick={() => navigate(item.path)}
              >
                <Icon className="nav-icon" size={18} strokeWidth={2} />
                <span className="nav-label">{item.label}</span>
              </button>
            );
          })}
        </nav>

        {/* Profile Section at Bottom */}
        <div className="sidebar-profile-section">
          <div className="user-profile-info">
            <div className="user-avatar">{getInitials(user?.name)}</div>
            <div className="user-details">
              <span className="user-name">{user?.name || "User"}</span>
              <span className="user-email">{user?.email || "Account"}</span>
            </div>
          </div>

          <button className="sidebar-logout-btn" onClick={handleLogout} title="Log Out">
            <LogOut size={16} strokeWidth={2} />
            <span>Log Out</span>
          </button>
        </div>
      </aside>

      {/* Page Content Container */}
      <div className="sidebar-main-content">{children}</div>
    </div>
  );
};

export default Sidebar;
