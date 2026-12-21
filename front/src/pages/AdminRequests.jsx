import { useEffect, useState } from "react";
import { getRequests } from "../api/requestApi"

export default function RequestList() {
  const [requests, setRequests] = useState([]);

    useEffect(() => {
        let cancelled = false;

        // 1. početna lista
        getRequests()
            .then((res) => {
                if (cancelled) return;
                setRequests((prev) => [...new Set([...res, ...prev])]);
            })
            .catch(() => {
            });

        // 2. novi zahtevi uživo
        const ws = new WebSocket("ws://localhost:5000/ws/requests");

        ws.onmessage = (e) => {
            const data = JSON.parse(e.data);
            if (data.type === "new_request") {
                setRequests((prev) =>
                    prev.includes(data.email) ? prev : [...prev, data.email]
                );
            }
        };

        return () => {
            cancelled = true;
            ws.close();
        };
    }, []);
  return (
    <div style={{ maxWidth: 480, margin: "2rem auto" }}>
      <h2>Zahtevi ({requests.length})</h2>

      {requests.length === 0 ? (
        <p>Nema aktivnih zahteva.</p>
      ) : (
        <ul>
          {requests.map((email) => (
            <li key={email}>{email}</li>
          ))}
        </ul>
      )}
    </div>
  );
}
