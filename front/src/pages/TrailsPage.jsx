import { useEffect, useState } from "react";
import { Link } from "react-router-dom";
import { deleteTrail, getTrails } from "../api/trailApi";
import { getAuthInfo } from "../../utils/auth";
import placeholderImage from "../trails-hero.jpg";
import "./TrailsPage.css";

// Stranica sa stazama: zaglavlje sa slikom planina koja se pri dnu stapa u pozadinu
export default function TrailsPage() {
  const [trails, setTrails] = useState([]);
  const [error, setError] = useState(null);
  const { isAuthenticated, role, userId } = getAuthInfo();

  // pri otvaranju stranice jednom ucita sve staze
  useEffect(() => {
    getTrails()
      .then((data) => setTrails(data))
      // greske iz JWT-a (npr. kad korisnik nije prijavljen) nemaju "message", pa ide zamenska poruka
      .catch((err) => setError(err.message || "Could not load trails. Please log in."));
  }, []);

  // brisanje: prvo potvrda, pa poziv backenda, pa se staza skloni iz liste (bez osvezavanja stranice)
  function handleDelete(id) {
    if (!window.confirm("Are you sure you want to delete this trail?")) return;

    deleteTrail(id)
      .then(() => setTrails(trails.filter((trail) => trail.id !== id)))
      .catch((err) => setError(err.message || "Could not delete the trail."));
  }

  return (
    <div className="trails-page">
      <section className="trails-hero">
        <h1 className="trails-hero-title">
          <span className="trails-hero-title-main">Trails</span>
          <span className="trails-hero-title-line" aria-hidden="true"></span>
          <span className="trails-hero-title-sub">Find your next hike</span>
        </h1>
      </section>

      {error && <p className="trails-error">{error}</p>}

      {/* lista staza kao kartice; slika je zamenska dok ne bude upload-a slika */}
      <div className="trails-grid">
        {/* red sa dugmicima: prijavljeni vide omiljene, a dodavanje staze samo autor
            (backend svakako proverava ulogu, ovde se dugme samo sakrije) */}
        {isAuthenticated && (
          <div className="trails-actions">
            <Link to="/fav_trails" className="trails-button">Favorites</Link>
            {role === "author" && (
              <Link to="/trails/new" className="trails-button trails-button-primary">+ Add trail</Link>
            )}
          </div>
        )}

        {trails.map((trail) => (
          <article key={trail.id} className="trail-card">
            <div className="trail-card-image">
              <img src={placeholderImage} alt="" />
              <span className={`trail-card-badge trail-card-badge-${trail.difficulty}`}>
                {trail.difficulty}
              </span>
            </div>

            <div className="trail-card-body">
              <h2 className="trail-card-title">
                {trail.name} / {trail.mountain_range}
              </h2>
              <p className="trail-card-meta">
                <span className="trail-card-type">{trail.trail_type.replaceAll("_", " ")}</span>
                {" › "}{trail.length_km} km › {trail.total_ascent_m} m
              </p>

              {trail.tags.length > 0 && (
                <ul className="trail-card-tags">
                  {trail.tags.map((tag) => (
                    <li key={tag.id} className="trail-card-tag">
                      {tag.name.replaceAll("_", " ")}
                    </li>
                  ))}
                </ul>
              )}

              {/* izmena i brisanje vidi samo autor staze (userId iz tokena je tekst, pa String) */}
              {String(trail.user_id) === userId && (
                <div className="trail-card-actions">
                  <Link to={`/trails/${trail.id}/edit`} className="trail-card-button">Edit</Link>
                  <button
                    type="button"
                    className="trail-card-button trail-card-button-delete"
                    onClick={() => handleDelete(trail.id)}
                  >
                    Delete
                  </button>
                </div>
              )}
            </div>
          </article>
        ))}
      </div>
    </div>
  );
}
