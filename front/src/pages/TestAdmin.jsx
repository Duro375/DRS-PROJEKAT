import { useState } from "react";

const API_URL = "/api/admin/"; // ako nemas Vite proxy, stavi punu adresu, npr. "http://localhost:5000/api/admin/"

export default function AdminPage() {
  const [loading, setLoading] = useState(false);
  const [response, setResponse] = useState(null);
  const [error, setError] = useState(null);

  const handleCall = async () => {
    setLoading(true);
    setResponse(null);
    setError(null);

    const token = localStorage.getItem("token");
    if (!token) {
      setError("No available token.");
      setLoading(false);
      return;
    }

    try {
      const res = await fetch(API_URL, {
        method: "POST",
        headers: { Authorization: `Bearer ${token}` },
      });

      if (res.status === 401) {
        // token istekao, los ili sesija ne postoji u Redisu
        localStorage.removeItem("token");
        setError("401: token no valid ahahahahahaha");
        return;
      }

      if (res.status === 403) {
        setError("403: no admin rights");
        return;
      }

      if (!res.ok) {
        setError(`Greska ${res.status}`);
        return;
      }

      setResponse(await res.text());
    } catch (e) {
      setError("Server is down");
    } finally {
      setLoading(false);
    }
  };

  return (
    <div style={{ maxWidth: 600, margin: "40px auto", fontFamily: "sans-serif" }}>
      <h1>Admin</h1>

      <button onClick={handleCall} disabled={loading}>
        {loading ? "Salje se stoko..." : "Test admin route"}
      </button>

      {error && <p style={{ color: "crimson" }}>{error}</p>}
      {response && <p style={{ color: "green" }}>{response}</p>}
    </div>
  );
}