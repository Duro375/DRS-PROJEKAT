import { useState } from "react";

const API_URL = "/api/register"; 

export default function RegisterPage() {
  const [loading, setLoading] = useState(false);
  const [result, setResult] = useState(null);
  const [error, setError] = useState(null);

  const handleRegister = async () => {
    setLoading(true);
    setResult(null);
    setError(null);

    const user = {
      first_name: "Marko",
      last_name: "Petrović",
      email: `marko.${Date.now()}@example.com`,
      password: "tajna1234",
      birth_date: "1995-04-23",
      gender: "M",
      country: "Serbia",
      street: "Knez Mihailova",
      street_number: "12",
    };

    try {
      const response = await fetch(API_URL, {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify(user),
      });

      const data = await response.json();

      if (!response.ok) {
        setError(data.message || `Greska ${response.status}`);
        return;
      }

      localStorage.setItem("token", data.token);
      print(data.token)
      setResult(data);
    } catch (e) {
      setError("Server nije dostupan");
    } finally {
      setLoading(false);
    }
  };

  return (
    <div style={{ maxWidth: 600, margin: "40px auto", fontFamily: "sans-serif" }}>
      <h1>Registration</h1>

      <button onClick={handleRegister} disabled={loading}>
        {loading ? "Salje se konju..." : "send registration data"}
      </button>

      {error && <p style={{ color: "crimson" }}>Error: {error}</p>}

      {result && (
        <div>
          <p style={{ color: "green" }}>Success yipeeeeeeeeeeeeeeeeeeeeeeeeeee</p>
          <pre style={{ background: "#f4f4f4", padding: 12, overflow: "auto" }}>
            {JSON.stringify(result, null, 2)}
          </pre>
        </div>
      )}
    </div>
  );
}
