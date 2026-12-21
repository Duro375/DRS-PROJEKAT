import { useEffect, useState } from "react";
import { Link } from "react-router-dom";
import { deleteTrail, getTrails } from "../api/trailApi";
import { addFavorite, getFavorites, removeFavorite } from "../api/favoriteTrailApi";
import { getAuthInfo } from "../../utils/auth";
import placeholderImage from "../trails-hero.jpg";
import "./TrailsPage.css";

// Stranica sa stazama: zaglavlje sa slikom planina koja se pri dnu stapa u pozadinu
export default function TrailsPage() {
  const [trails, setTrails] = useState([]);
  const [error, setError] = useState(null);
  const [favoriteIds, setFavoriteIds] = useState([]); // id-jevi omiljenih staza prijavljenog korisnika
  const { isAuthenticated, role, userId } = getAuthInfo();

  // pri otvaranju stranice jednom ucita sve staze
  useEffect(() => {
    getTrails()
      .then((data) => setTrails(data))
      // greske iz JWT-a (npr. kad korisnik nije prijavljen) nemaju "message", pa ide zamenska poruka
      .catch((err) => setError(err.message || "Could not load trails. Please log in."));
  }, []);

  // omiljene staze ucitava samo prijavljen korisnik; backend vraca [{trail_id}], a cuvaju se samo id-jevi
  useEffect(() => {
    if (!isAuthenticated) return;
    getFavorites()
      .then((data) => setFavoriteIds(data.map((f) => f.trail_id)))
      .catch((err) => setError(err.message || "Could not load favorites."));
  }, []);

  // klik na srce: ako je staza vec u omiljenim uklanja je (srce se isprazni), inace je dodaje (srce se popuni)
  function favorite(id) {
    if (favoriteIds.includes(id)) {
      removeFavorite(id)
        .then(() => setFavoriteIds(favoriteIds.filter((favoriteId) => favoriteId !== id)))
        .catch((err) => setError(err.message || "Could not remove from favorites."));
      return;
    }

    addFavorite(id)
      .then(() => setFavoriteIds([...favoriteIds, id]))
      .catch((err) => setError(err.message || "Could not add to favorites."));
  }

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
              <img src={trail.image_url || placeholderImage} alt="" />
              {/* srce za omiljene; popunjeno ako je staza vec u omiljenim.
                  Nema ga za goste ni na svojim stazama, jer backend to ne dozvoljava */}
              {isAuthenticated && String(trail.user_id) !== userId && (
                <button
                  type="button"
                  className={`trail-card-favorite ${favoriteIds.includes(trail.id) ? "trail-card-favorite-active" : ""}`}
                  aria-label={favoriteIds.includes(trail.id) ? "Remove from favorites" : "Add to favorites"}
                  onClick={() => favorite(trail.id)}
                >
                  <svg viewBox="0 0 24 24" aria-hidden="true">
                    <path d="M12 20.5s-7.5-4.6-9.3-9.2C1.4 8 3.4 4.5 7 4.5c2 0 3.5 1.1 5 3 1.5-1.9 3-3 5-3 3.6 0 5.6 3.5 4.3 6.8-1.8 4.6-9.3 9.2-9.3 9.2z" />
                  </svg>
                </button>
              )}
              <span className={`trail-card-badge trail-card-badge-${trail.difficulty}`}>
                {trail.difficulty}
              </span>
            </div>

            <div className="trail-card-body">
              {/* naziv vodi na stranicu sa detaljima staze */}
              <h2 className="trail-card-title">
                <Link to={`/trails/${trail.id}`}>{trail.name} / {trail.mountain_range}</Link>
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
