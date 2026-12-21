import { useEffect, useState } from "react";
import { Link, useNavigate, useParams } from "react-router-dom";
import { getTags, getTrailById, updateTrail, uploadImage } from "../api/trailApi";
import "./TrailsPage.css";
import "./TrailFormPage.css";

// Forma za izmenu staze: ista kao za dodavanje, samo su polja popunjena podacima postojece staze.
// Klasa "trails-page" daje istu pozadinu sa planinama kao na listi staza (pravilo je u TrailsPage.css).
export default function UpdateFormPage() {
  const { id } = useParams(); // broj staze iz adrese /trails/5/edit
  const navigate = useNavigate();
  const [trail, setTrail] = useState(null); // staza sa backenda; null dok ne stigne
  const [error, setError] = useState(null);
  const [tags, setTags] = useState([]); // sve oznake sa backenda

  // pri otvaranju forme ucita sve oznake, da bi kvadratici imali pravi id iz baze
  useEffect(() => {
    getTags()
      .then((data) => setTags(data))
      .catch((err) => setError(err.message || "Could not load tags."));
  }, []);

  // pri otvaranju stranice ucita stazu koja se menja
  useEffect(() => {
    getTrailById(id)
      .then((data) => setTrail(data))
      .catch((err) => setError(err.message || "Could not load the trail."));
  }, [id]);

  // isto kao kod dodavanja, samo updateTrail sa id-jem
  function handleSubmit(e) {
    e.preventDefault();
    const formData = new FormData(e.target.form);
    const data = Object.fromEntries(formData);
    // sve stiklirane oznake (fromEntries bi zadrzao samo poslednju), kao brojevi
    data.tag_ids = formData.getAll("tag_ids").map(Number);
    // polja sa brojevima: tekst u broj, a prazno u null
    ["length_km", "total_ascent_m", "highest_point_m", "highest_point_latitude", "highest_point_longitude", "estimated_duration_min", "recommended_group_size"]
      .forEach((key) => { data[key] = data[key] === "" ? null : Number(data[key]); });

    const file = formData.get("image");
    delete data.image;

    // bez nove slike salje se stari image_id, inace bi staza ostala bez slike
    if (file.size > 0) {
      uploadImage(file)
        .then((imageId) => updateTrail(id, { ...data, image_id: imageId }))
        .then(() => navigate("/trails"))
        .catch((err) => setError(err.message || "Could not save the trail."));
    } else {
      updateTrail(id, { ...data, image_id: trail.image_id })
        .then(() => navigate("/trails"))
        .catch((err) => setError(err.message || "Could not save the trail."));
    }
  }

  // dok staza ne stigne, forma se ne prikazuje (defaultValue radi samo pri prvom prikazu polja)
  if (!trail) {
    return (
      <div className="trails-page trail-form-page">
        {error ? <p className="trails-error">{error}</p> : <p>Loading...</p>}
      </div>
    );
  }

  // "?? ''" : ako vrednost nije uneta (null), polje ostaje prazno
  return (
    <div className="trails-page trail-form-page">
      <h1 className="trail-form-title">Edit trail</h1>
      {error && <p className="trails-error">{error}</p>}

      <form className="trail-form">
        {/* leva kolona: sva polja sa podacima o stazi */}
        <div className="trail-form-card">
          <h2 className="trail-form-section">Basic info</h2>
          <div className="trail-form-row">
            <label className="trail-form-field trail-form-field-wide">
              Name
              <input type="text" name="name" defaultValue={trail.name} />
            </label>
            <label className="trail-form-field">
              Mountain range
              <input type="text" name="mountain_range" defaultValue={trail.mountain_range} />
            </label>
          </div>
          <div className="trail-form-row">
            <label className="trail-form-field">
              Trail type
              <select name="trail_type" defaultValue={trail.trail_type}>
                <option value="loop">Loop</option>
                <option value="one_way">One way</option>
                <option value="summit_climb">Summit climb</option>
                <option value="ridge">Ridge</option>
                <option value="riverside">Riverside</option>
              </select>
            </label>
            <label className="trail-form-field">
              Difficulty
              <select name="difficulty" defaultValue={trail.difficulty}>
                <option value="easy">Easy</option>
                <option value="moderate">Moderate</option>
                <option value="hard">Hard</option>
              </select>
            </label>
          </div>

          <h2 className="trail-form-section">Route</h2>
          <div className="trail-form-row">
            <label className="trail-form-field">
              Length (km)
              <input type="number" name="length_km" step="0.01" defaultValue={trail.length_km} />
            </label>
            <label className="trail-form-field">
              Total ascent (m)
              <input type="number" name="total_ascent_m" defaultValue={trail.total_ascent_m} />
            </label>
            <label className="trail-form-field">
              Highest point (m)
              <input type="number" name="highest_point_m" defaultValue={trail.highest_point_m} />
            </label>
          </div>
          <div className="trail-form-row">
            <label className="trail-form-field">
              Latitude
              <input type="number" name="highest_point_latitude" step="any" defaultValue={trail.highest_point_latitude ?? ""} />
            </label>
            <label className="trail-form-field">
              Longitude
              <input type="number" name="highest_point_longitude" step="any" defaultValue={trail.highest_point_longitude ?? ""} />
            </label>
          </div>

          <h2 className="trail-form-section">Planning</h2>
          <div className="trail-form-row">
            <label className="trail-form-field">
              Season
              <select name="recommended_season" defaultValue={trail.recommended_season ?? "spring"}>
                <option value="spring">Spring</option>
                <option value="summer">Summer</option>
                <option value="autumn">Autumn</option>
                <option value="winter">Winter</option>
                <option value="year_round">Year round</option>
              </select>
            </label>
            <label className="trail-form-field">
              Start time
              <select name="start_time_of_day" defaultValue={trail.start_time_of_day ?? "morning"}>
                <option value="morning">Morning</option>
                <option value="noon">Noon</option>
                <option value="afternoon">Afternoon</option>
              </select>
            </label>
            <label className="trail-form-field">
              Duration (min)
              <input type="number" name="estimated_duration_min" defaultValue={trail.estimated_duration_min ?? ""} />
            </label>
            <label className="trail-form-field">
              Group size
              <input type="number" name="recommended_group_size" defaultValue={trail.recommended_group_size ?? ""} />
            </label>
          </div>

          <h2 className="trail-form-section">Details</h2>
          <div className="trail-form-row">
            <label className="trail-form-field">
              Route description
              <textarea name="route_description" rows="5" defaultValue={trail.route_description ?? ""} />
            </label>
            <label className="trail-form-field">
              Required equipment
              <textarea name="required_equipment" rows="5" defaultValue={trail.required_equipment ?? ""} />
            </label>
          </div>
        </div>

        {/* desna kolona: slika, oznake i dugmad */}
        <div className="trail-form-card">
          <h2 className="trail-form-section">Image</h2>
          <input type="file" name="image" accept="image/*" />

          {/* po jedan kvadratic za svaku oznaku; stiklirane su one koje staza vec ima */}
          <h2 className="trail-form-section">Tags</h2>
          <div className="trail-form-tags">
            {tags.map((tag) => (
              <label key={tag.id}>
                <input type="checkbox" name="tag_ids" value={tag.id}
                  defaultChecked={trail.tags.some((t) => t.id === tag.id)} /> {tag.name.replaceAll("_", " ")}
              </label>
            ))}
          </div>

          <div className="trail-form-actions">
            <Link to="/trails" className="trails-button">Cancel</Link>
            <button type="button" className="trails-button trails-button-primary" onClick={handleSubmit}>Save trail</button>
          </div>
        </div>
      </form>
    </div>
  );
}
