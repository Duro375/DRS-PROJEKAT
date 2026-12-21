import { NavLink, Outlet, useNavigate } from "react-router-dom";
import { useEffect } from "react";
import { getAuthInfo } from "../../utils/auth";
import logo from "../../src/logo.png";
import placeholder from "../../src/placeholder.png";
import Footer from "./Footer";
import { authHeaders } from "../../src/api/request";

// U Layour se upisuju razliciti linkovi u zavisnosti od toga da li je korisnik ulogovan i koja mu je uloga.
// Uglavnom, po ovom primeru se registruju sve rute, i u gornjem tabu se prikazuju u zavisnosti statusa naloga
// Ako nekoj stranici ima pristup vise uloga, onda se ona registruje u vise nav array-a. Na primer, stranica /trails je dostupna svima, pa je registrovana u sva cetiri nav array-a.
// Samo se registruju, i odmah su dostupne u tab-u gore
const guestNav = [
  { to: "/test", label: "Test Data (remove later)" },
  { to: "/trails", label: "Trails" }
];

const readerNav = [
  { to: "/test", label: "Test Data (remove later)" },
  { to: "/trails", label: "Trails" },
  { to: "/fav_trails", label: "Favorite Trails" },
  { to: "/hike_logs", label: "Hike Logs" },
];

const authorNav = [
  { to: "/test", label: "Test Data (remove later)" },
  { to: "/trails", label: "Trails" },
  { to: "/your_trails", label: "Your Trails" },
]

const adminNav = [
  { to: "/admin/", label: "Admin Dashboard" },
  { to: "/admin/requests", label: "Requests" },
  { to: "/test", label: "Test Data (remove later)" },
  { to: "/trails", label: "Trails" },
];

export default function Layout() {
  const navigate = useNavigate();
  const { isAuthenticated, role } = getAuthInfo();

  useEffect(() => {
    if (!isAuthenticated) return undefined;

    const token = localStorage.getItem("token");
    if (!token) return undefined;

    let stopped = false;
    let reconnectTimer;
    let socket;

    const connect = () => {
      if (stopped) return;
      const socketUrl = new URL("/ws/session", window.location.href);
      socketUrl.protocol = socketUrl.protocol === "https:" ? "wss:" : "ws:";
      socket = new WebSocket(socketUrl);

      socket.onopen = () => socket.send(token);
      socket.onmessage = (event) => {
        try {
          const message = JSON.parse(event.data);
          if (message.type !== "session_revoked") return;

          localStorage.removeItem("token");
          navigate("/login", {
            replace: true,
            state: { message: message.message },
          });
        } catch (error) {
          console.error("Invalid session WebSocket message", error);
        }
      };
      socket.onclose = (event) => {
        if (stopped) return;
        if (event.code === 1008) {
          localStorage.removeItem("token");
          navigate("/login", {
            replace: true,
            state: {
              message: "Your session has ended. Please sign in again.",
            },
          });
          return;
        }
        reconnectTimer = window.setTimeout(connect, 3000);
      };
    };

    connect();
    return () => {
      stopped = true;
      window.clearTimeout(reconnectTimer);
      socket?.close();
    };
  }, [isAuthenticated, navigate]);

  const nav =
    role === "admin"
      ? adminNav
      : role === "author"
        ? authorNav
        : isAuthenticated
          ? readerNav
          : guestNav;

  const logout = () => {
    localStorage.removeItem("token");
    navigate("/", { replace: true });
  };

  const promoteRequest = ()=>
  {
      fetch("/api/request", { headers: authHeaders(), method: "POST" })
      .then((res) => {
        if (!res.ok) console.error("Request failed")
        return res.json();
      })
      .then((data) => console.log(data))
      .catch((err) => console.error(err));
  }

  return (
    <div className="layout">
      <header className="layout-header">
        <div className="layout-header-inner">
          {/* LEFT - Logo */}
          <div className="layout-brand">
            <div className="layout-logo-box">
              <img src={logo} className="layout-logo-img" />
            </div>

            <button className="layout-title" onClick={() => navigate("/")}>
              PR Hiking 
            </button>
          </div>

          {/* CENTER - Navigation */}
          <nav className="layout-nav">
            {nav.map((item) => (
              <NavLink
                key={item.to}
                to={item.to}
                end
                className={({ isActive }) =>
                  isActive
                    ? "layout-nav-link layout-nav-link-active"
                    : "layout-nav-link"
                }
              >
                {item.label}
              </NavLink>
            ))}
          </nav>

          {/* RIGHT - User */}
          <div className="layout-user">
            {isAuthenticated && (
              <div className="layout-user-actions">
                <button
                  onClick={() =>
                    navigate(role === "admin" ? "/admin_info" : "/user_info")
                  }
                  className="layout-avatar-button"
                >
                  <img src={placeholder} className="layout-avatar-img" alt="Profile" />
                </button>
              </div>
            )}

            { (isAuthenticated && (role === "reader")) && 
              <button 
                  onClick={ promoteRequest }
                  className="layout-auth-button">
                    Promote Request
              </button>
            }

            <button
              onClick={isAuthenticated ? logout : () => navigate("/login")}
              className="layout-auth-button"
            >
              {isAuthenticated ? "Log out" : "Log in"}
            </button>
          </div>
        </div>
      </header>

      <main className="layout-main main-scroll">
        <div className="layout-content">
          <Outlet />
        </div>
        <Footer />
      </main>
    </div>
  );
}