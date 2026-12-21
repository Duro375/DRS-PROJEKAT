import { useEffect, useState } from "react";
import { getTrails } from "../api/trailApi";
import { getFavorites } from "../api/favoriteTrailApi";
import placeholderImage from "../trails-hero.jpg";
import "./TrailsPage.css";

// Stranica sa omiljenim stazama: isti izgled kao lista staza, samo bez srca i dugmica
export default function FavoriteTrailsPage() {
  const [trails, setTrails] = useState([]);
  const [error, setError] = useState(null);

  // backend za omiljene vraca samo [{trail_id}], pa se od svih staza zadrze samo omiljene
  useEffect(() => {
    Promise.all([getTrails(), getFavorites()])
      .then(([allTrails, favorites]) => {
        const favoriteIds = favorites.map((f) => f.trail_id);
        setTrails(allTrails.filter((trail) => favoriteIds.includes(trail.id)));
      })
      .catch((err) => setError(err.message || "Could not load favorite trails. Please log in."));
  }, []);

  return (
    <div className="trails-page">
      <section className="trails-hero">
        <h1 className="trails-hero-title">
          <span className="trails-hero-title-main">Favorites</span>
          <span className="trails-hero-title-line" aria-hidden="true"></span>
          <span className="trails-hero-title-sub">Your saved hikes</span>
        </h1>
      </section>

      {error && <p className="trails-error">{error}</p>}

      {/* omiljene staze kao kartice; slika je zamenska dok ne bude upload-a slika */}
      <div className="trails-grid">
        {trails.map((trail) => (
          <article key={trail.id} className="trail-card">
            <div className="trail-card-image">
              <img src={trail.image_url || placeholderImage} alt="" />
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
            </div>
          </article>
        ))}
      </div>
    </div>
  );
}
