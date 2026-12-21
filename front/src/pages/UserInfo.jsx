import { useEffect, useState } from "react";
import placeholder from "../placeholder.png";
import { authHeaders } from "../api/request";

const EMPTY_VALUE = "Not provided";

function formatValue(value) {
  if (value === null || value === undefined || value === "") {
    return EMPTY_VALUE;
  }
  return value;
}

function formatBirthDate(value) {
  if (!value) return EMPTY_VALUE;
  return new Date(`${value}T00:00:00`).toLocaleDateString();
}

export default function UserInfo() {
  const [userInfo, setUserInfo] = useState(null);
  const [error, setError] = useState("");
  const [loading, setLoading] = useState(true);
  const [isImageOpen, setIsImageOpen] = useState(false);

  useEffect(() => {
    const controller = new AbortController();

    async function loadUserInfo() {
      try {
        const response = await fetch("/api/users/me", {
          headers: authHeaders(),
          signal: controller.signal,
        });
        const data = await response.json();

        if (!response.ok) {
          throw new Error(data.message || `Could not load profile (${response.status})`);
        }

        setUserInfo(data.user);
      } catch (requestError) {
        if (requestError.name !== "AbortError") {
          setError(requestError.message || "Could not load profile.");
        }
      } finally {
        if (!controller.signal.aborted) {
          setLoading(false);
        }
      }
    }

    loadUserInfo();
    return () => controller.abort();
  }, []);

  if (loading) {
    return <p className="user-info-status" role="status">Loading profile...</p>;
  }

  if (error) {
    return <p className="user-info-error" role="alert">{error}</p>;
  }

  if (!userInfo) {
    return <p className="user-info-status">Profile information is unavailable.</p>;
  }

  const details = [
    ["First name", userInfo.first_name],
    ["Last name", userInfo.last_name],
    ["Email", userInfo.email],
    ["Date of birth", formatBirthDate(userInfo.birth_date)],
    ["Gender", userInfo.gender],
    ["Country", userInfo.country],
    ["Street", userInfo.street],
    ["Street number", userInfo.street_number],
    ["Role", userInfo.role],
  ];

  return (
    <section className="user-info-card" aria-labelledby="user-info-title">
      <div className="user-info-avatar">
        <button
          className="user-info-avatar-button"
          type="button"
          aria-label="Enlarge profile image"
          onClick={() => setIsImageOpen(true)}
        >
          <img src={placeholder} alt="" />
        </button>
      </div>
      <div className="user-info-content">
        <h1 className="user-info-title" id="user-info-title">Your profile</h1>
        <dl className="user-info-details">
          {details.map(([label, value]) => (
            <div className="user-info-detail" key={label}>
              <dt>{label}</dt>
              <dd>
                {label === "Role" ? (
                  <span className={`admin-role-badge admin-role-${value}`}>
                    {formatValue(value)}
                  </span>
                ) : (
                  formatValue(value)
                )}
              </dd>
            </div>
          ))}
        </dl>
      </div>
      {isImageOpen && (
        <button
          className="user-info-lightbox"
          type="button"
          aria-label="Close enlarged profile image"
          onClick={() => setIsImageOpen(false)}
        >
          <img
            src={placeholder}
            alt="Enlarged profile"
            onClick={(event) => event.stopPropagation()}
          />
        </button>
      )}
    </section>
  );
}
