import { useEffect, useState } from "react";
import { useParams } from "react-router-dom";
import { getTrailById } from "../api/trailApi";
import { getAverageRating, rateTrail } from "../api/ratingApi";
import { addComment, getComments } from "../api/commentApi";
import { getAuthInfo } from "../../utils/auth";
import placeholderImage from "../trails-hero.jpg";
import "./TrailsPage.css";
import "./TrailDetailsPage.css";

// Stranica jedne staze: velika slika sa nazivom, a ispod svi detalji.
// Klasa "trails-page" daje istu pozadinu sa planinama kao na listi staza (pravilo je u TrailsPage.css).
export default function TrailDetailsPage() {
  const { id } = useParams(); // broj staze iz adrese /trails/5
  const [trail, setTrail] = useState(null); // null dok staza ne stigne
  const [error, setError] = useState(null);
  const [average, setAverage] = useState(null); // prosecna ocena; null dok niko nije ocenio
  const [myRating, setMyRating] = useState(0); // ocena koju je korisnik upravo dao (0 = nije ocenio)
  const [comments, setComments] = useState([]);
  const [commentError, setCommentError] = useState(null); // greska kod komentara, prikazuje se uz formu
  const { userId } = getAuthInfo();

  useEffect(() => {
    getTrailById(id)
      .then((data) => setTrail(data))
      .catch((err) => setError(err.message || "Could not load the trail."));
  }, [id]);

  useEffect(() => {
    getAverageRating(id)
      .then((avg) => setAverage(avg))
      .catch((err) => setError(err.message || "Could not load the rating."));
  }, [id]);

  useEffect(() => {
    getComments(id)
      .then((data) => setComments(data))
      .catch((err) => setCommentError(err.message || "Could not load comments."));
  }, [id]);

  // slanje komentara: posle uspeha se forma isprazni i lista ponovo ucita, da se vidi i novi komentar
  function handleComment(e) {
    e.preventDefault();
    const form = e.target;
    const data = Object.fromEntries(new FormData(form));
    addComment(id, data)
      .then(() => {
        form.reset();
        setCommentError(null);
        return getComments(id);
      })
      .then((list) => setComments(list))
      .catch((err) => setCommentError(err.message || "Could not post the comment."));
  }

  // klik na zvezdicu: posalje ocenu, zapamti je (zvezdice do nje ostaju popunjene) i ucita novi prosek
  function rate(stars) {
    rateTrail(id, stars)
      .then(() => {
        setMyRating(stars);
        return getAverageRating(id);
      })
      .then((avg) => setAverage(avg))
      .catch((err) => setError(err.message || "Could not rate the trail."));
  }

  if (!trail) {
    return (
      <div className="trails-page trail-details-page">
        {error ? <p className="trails-error">{error}</p> : <p>Loading...</p>}
      </div>
    );
  }

  // vrednosti iz baze kao tekst za prikaz: "summit_climb" -> "summit climb", a prazno -> "—"
  const text = (value) => (value === null || value === undefined || value === "" ? "—" : String(value).replaceAll("_", " "));

  return (
    <div className="trails-page trail-details-page">
      {/* velika slika sa nazivom staze preko donjeg dela; slika je zamenska dok ne bude upload-a */}
      <section className="trail-details-hero">
        <img src={trail.image_url || placeholderImage} alt="" />
        <span className={`trail-card-badge trail-card-badge-${trail.difficulty}`}>{trail.difficulty}</span>
        <div className="trail-details-hero-text">
          <h1 className="trail-details-title">{trail.name}</h1>
          <p className="trail-details-subtitle">{trail.mountain_range}</p>
        </div>
      </section>

      <div className="trail-details-card">
        {/* najvazniji brojevi u jednom redu */}
        <div className="trail-details-stats">
          <div className="trail-details-stat">
            <span className="trail-details-stat-value">{trail.length_km} km</span>
            <span className="trail-details-stat-label">Length</span>
          </div>
          <div className="trail-details-stat">
            <span className="trail-details-stat-value">{trail.total_ascent_m} m</span>
            <span className="trail-details-stat-label">Total ascent</span>
          </div>
          <div className="trail-details-stat">
            <span className="trail-details-stat-value">{trail.highest_point_m} m</span>
            <span className="trail-details-stat-label">Highest point</span>
          </div>
          <div className="trail-details-stat">
            <span className="trail-details-stat-value">
              {trail.estimated_duration_min ? `${trail.estimated_duration_min} min` : "—"}
            </span>
            <span className="trail-details-stat-label">Duration</span>
          </div>
        </div>

        {/* ostali podaci kao parovi naziv - vrednost */}
        <dl className="trail-details-info">
          <div>
            <dt>Trail type</dt>
            <dd>{text(trail.trail_type)}</dd>
          </div>
          <div>
            <dt>Season</dt>
            <dd>{text(trail.recommended_season)}</dd>
          </div>
          <div>
            <dt>Start time</dt>
            <dd>{text(trail.start_time_of_day)}</dd>
          </div>
          <div>
            <dt>Group size</dt>
            <dd>{text(trail.recommended_group_size)}</dd>
          </div>
          <div>
            <dt>Coordinates</dt>
            <dd>
              {trail.highest_point_latitude !== null && trail.highest_point_longitude !== null
                ? `${trail.highest_point_latitude}, ${trail.highest_point_longitude}`
                : "—"}
            </dd>
          </div>
        </dl>

        {trail.tags.length > 0 && (
          <ul className="trail-card-tags">
            {trail.tags.map((tag) => (
              <li key={tag.id} className="trail-card-tag">{tag.name.replaceAll("_", " ")}</li>
            ))}
          </ul>
        )}

        <h2 className="trail-details-section">Rating</h2>
        <p className="trail-rating-average">
          {average !== null ? `${average.toFixed(1)} / 5` : "No ratings yet"}
        </p>

        {/* zvezdice za ocenu; autor svoju stazu ne moze da oceni (backend to odbija), pa ih ne vidi.
            U kodu idu od 5 ka 1, a CSS ih okrene (row-reverse), da bi hover mogao da oboji
            zvezdicu ispod misa i sve levo od nje */}
        {String(trail.user_id) !== userId && (
          <div className="trail-rating-stars">
            {[5, 4, 3, 2, 1].map((stars) => (
              <button
                key={stars}
                type="button"
                className={`trail-rating-star ${stars <= myRating ? "trail-rating-star-active" : ""}`}
                aria-label={`Rate ${stars} out of 5`}
                onClick={() => rate(stars)}
              >
                <svg viewBox="0 0 24 24" aria-hidden="true">
                  <path d="M12 2.5l2.9 6 6.6.9-4.8 4.6 1.2 6.5L12 17.4l-5.9 3.1 1.2-6.5L2.5 9.4l6.6-.9z" />
                </svg>
              </button>
            ))}
          </div>
        )}
        {error && <p className="trails-error">{error}</p>}

        <h2 className="trail-details-section">Route description</h2>
        <p className="trail-details-text">{trail.route_description || "—"}</p>

        <h2 className="trail-details-section">Required equipment</h2>
        <p className="trail-details-text">{trail.required_equipment || "—"}</p>
      </div>

      {/* komentari: forma za novi, a ispod svi komentari staze */}
      <div className="trail-details-card">
        <h2 className="trail-details-section trail-comments-heading">Comments</h2>

        <form className="trail-comment-form" onSubmit={handleComment}>
          <input type="text" name="title" placeholder="Title" maxLength="100" />
          <textarea name="body" rows="3" placeholder="Share your experience on this trail" />
          <button type="submit" className="trails-button trails-button-primary">Post comment</button>
        </form>
        {commentError && <p className="trails-error">{commentError}</p>}

        {comments.length === 0 ? (
          <p className="trail-details-text trail-comments-empty">No comments yet.</p>
        ) : (
          <ul className="trail-comments">
            {comments.map((comment) => (
              <li key={comment.id} className="trail-comment">
                <h3 className="trail-comment-title">{comment.title}</h3>
                <p className="trail-details-text">{comment.body}</p>
              </li>
            ))}
          </ul>
        )}
      </div>
    </div>
  );
}
