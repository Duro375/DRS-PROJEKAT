import { useState } from "react";
import { useLocation, useNavigate } from "react-router-dom";
import logo from "../../src/logo.png";


export function LoginForm() {
    const [error, setError] = useState("");
    const [email, setEmail] = useState("");
    const [password, setPassword] = useState("");
    const [loading, setLoading] = useState(false);
    const navigate = useNavigate();
    const location = useLocation();
    const sessionMessage = location.state?.message;

    async function handleLogin(event) {
      event.preventDefault();
      setError("");
      setLoading(true);

      try {
        const response = await fetch("/api/login", {
          method: "POST",
          headers: { "Content-Type": "application/json" },
          body: JSON.stringify({ email, password }),
        });
        const data = await response.json();

        if (!response.ok) {
          setError(data.message || "Login failed");
          return;
        }

        localStorage.setItem("token", data.token);
        navigate("/");
      } catch {
        setError("The server is unavailable.");
      } finally {
        setLoading(false);
      }
    }

  return (
    <div className="login-page">
      <div className="wrapper">
        <div className="header">
          <div className="logoBox">
            <img src={logo} className="logo"/>
          </div>
          <h1 className="title">Welcome back</h1>
          <p className="subtitle">Sign in to your account</p>
        </div>
      {error && (
          <div className="error">
            {error}
          </div>
        )}
      {sessionMessage && (
        <div className="login-session-message" role="status">
          {sessionMessage}
        </div>
      )}

        <form className="form" onSubmit={handleLogin}>
          <div>
            <label className="label" for="email">E-mail</label>
            <input type="email" id="email" value={email} onChange={e => setEmail(e.target.value)} required className="input" placeholder="your_email@example.com" />
          </div>
          <div>
            <label className="label" for="password">Password</label>
            <input type="password" id="password" value={password} onChange={e => setPassword(e.target.value)} required className="input" placeholder="••••••••" />
          </div>
          <button type="submit" className="submit" disabled={loading}>
            {loading ? "Signing in..." : "Sign in"}
          </button>
        </form>

        <p className="footer">
          Don't have an account?{" "}
          <a href="/register" className="link">Create one</a>
        </p>
        
      </div>
    </div>
  );
}