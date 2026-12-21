import { useEffect, useState } from "react";
import { decideRequest, getRequests } from "../api/requestApi";

export default function RequestList() {
  const [requests, setRequests] = useState([]);
  const [reasons, setReasons] = useState({});
  const [processingEmail, setProcessingEmail] = useState(null);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState(null);
  const [success, setSuccess] = useState(null);

  useEffect(() => {
    let cancelled = false;
    const token = localStorage.getItem("token");

    getRequests()
      .then((res) => {
        if (!cancelled) setRequests(res);
      })
      .catch((requestError) => {
        if (!cancelled) {
          setError(
            requestError instanceof Error
              ? requestError.message
              : "Failed to load role requests."
          );
        }
      })
      .finally(() => {
        if (!cancelled) setLoading(false);
      });

    const socketUrl = new URL("/ws/requests", window.location.href);
    socketUrl.protocol = socketUrl.protocol === "https:" ? "wss:" : "ws:";
    const ws = new WebSocket(socketUrl);

    ws.onopen = () => {
      if (token) ws.send(token);
    };

    ws.onmessage = (event) => {
      try {
        const data = JSON.parse(event.data);
        if (data.type === "new_request") {
          setRequests((current) =>
            current.some((user) => user.email === data.user.email)
              ? current
              : [...current, data.user]
          );
        } else if (data.type === "request_decided") {
          setRequests((current) =>
            current.filter((user) => user.email !== data.email)
          );
        }
      } catch {
        setError("Received an invalid message from the server.");
      }
    };

    ws.onerror = () => {
      if (!cancelled) setError("The live request connection is unavailable.");
    };

    return () => {
      cancelled = true;
      ws.close();
    };
  }, []);

  const handleDecision = async (email, decision) => {
    const reason = reasons[email]?.trim() || "";
    if (decision === "rejected" && !reason) {
      setError("Enter a reason before rejecting this request.");
      return;
    }

    setProcessingEmail(email);
    setError(null);
    setSuccess(null);
    try {
      const result = await decideRequest(email, decision, reason);
      setRequests((current) =>
        current.filter((user) => user.email !== email)
      );
      setSuccess(result.message);
    } catch (requestError) {
      setError(
        requestError instanceof Error
          ? requestError.message
          : "Failed to process the role request."
      );
    } finally {
      setProcessingEmail(null);
    }
  };

  return (
    <section className="admin-page admin-requests">
      <header className="admin-page-header">
        <div className="admin-request-heading">
          <h1>Author requests</h1>
          <span
            className={`admin-request-bell ${
              requests.length > 0 ? "admin-request-bell-active" : ""
            }`}
            role="img"
            aria-label={`${requests.length} pending author ${
              requests.length === 1 ? "request" : "requests"
            }`}
          >
            <svg viewBox="0 0 24 24" aria-hidden="true">
              <path d="M12 22a2 2 0 0 0 2-2h-4a2 2 0 0 0 2 2Zm6-6v-5a6 6 0 0 0-4.5-5.8V4a1.5 1.5 0 0 0-3 0v1.2A6 6 0 0 0 6 11v5l-2 2v1h16v-1l-2-2Z" />
            </svg>
            {requests.length > 0 && (
              <span className="admin-request-count" aria-hidden="true">
                {requests.length > 99 ? "99+" : requests.length}
              </span>
            )}
          </span>
        </div>
      </header>
      {loading && (
        <p className="admin-feedback admin-feedback-neutral" role="status">
          Loading requests...
        </p>
      )}
      {error && (
        <p className="admin-feedback admin-feedback-error" role="alert">
          {error}
        </p>
      )}
      {success && (
        <p className="admin-feedback admin-feedback-success" role="status">
          {success}
        </p>
      )}
      {!loading && !error && requests.length === 0 ? (
        <div className="admin-empty-state">
          <h2>All caught up</h2>
          <p>There are no pending author requests.</p>
        </div>
      ) : requests.length > 0 ? (
        <ul className="admin-request-list">
          {requests.map((user) => (
            <li className="admin-request-item" key={user.email}>
              <div className="admin-request-applicant">
                <p className="admin-request-section-label">Applicant</p>
                <dl className="admin-request-user-details">
                  <div className="admin-request-user-column">
                    <div>
                      <dt>First name</dt>
                      <dd>{user.first_name}</dd>
                    </div>
                    <div>
                      <dt>Last name</dt>
                      <dd>{user.last_name}</dd>
                    </div>
                    <div>
                      <dt>Role</dt>
                      <dd>
                        <span className={`admin-role-badge admin-role-${user.role}`}>
                          {user.role}
                        </span>
                      </dd>
                    </div>
                  </div>
                  <div className="admin-request-user-column">
                    <div>
                      <dt>ID</dt>
                      <dd>{user.id}</dd>
                    </div>
                    <div>
                      <dt>Email</dt>
                      <dd><strong>{user.email}</strong></dd>
                    </div>
                  </div>
                </dl>
              </div>
              <div className="admin-request-review">
                <label>
                  Rejection reason
                  <textarea
                    maxLength={1000}
                    value={reasons[user.email] || ""}
                    onChange={(event) =>
                      setReasons((current) => ({
                        ...current,
                        [user.email]: event.target.value,
                      }))
                    }
                    disabled={processingEmail !== null}
                  />
                </label>
                <div className="admin-request-actions">
                  <button
                    type="button"
                    className="admin-button admin-button-easy"
                    disabled={processingEmail !== null}
                    onClick={() => handleDecision(user.email, "approved")}
                  >
                    {processingEmail === user.email ? "Processing..." : "Approve"}
                  </button>
                  <button
                    type="button"
                    className="admin-button admin-button-moderate"
                    disabled={processingEmail !== null}
                    onClick={() => handleDecision(user.email, "rejected")}
                  >
                    Reject
                  </button>
                </div>
              </div>
            </li>
          ))}
        </ul>
      ) : null}
    </section>
  );
}
