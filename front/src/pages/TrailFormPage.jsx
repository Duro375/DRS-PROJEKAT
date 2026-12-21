import "./TrailsPage.css";
import "./TrailFormPage.css";
import { useEffect, useState } from "react";
import { Link, useNavigate } from "react-router-dom";
import { addTrail, getTags, uploadImage } from "../api/trailApi";

// Forma za dodavanje staze (kasnije i za izmenu). Za sada samo izgled, bez logike.
// Klasa "trails-page" daje istu pozadinu sa planinama kao na listi staza (pravilo je u TrailsPage.css).
export default function TrailFormPage() {

  const navigate = useNavigate();
  const [error, setError] = useState(null);
  const [tags, setTags] = useState([]); // sve oznake sa backenda

  // pri otvaranju forme ucita sve oznake, da bi kvadratici imali pravi id iz baze
  useEffect(() => {
    getTags()
      .then((data) => setTags(data))
      .catch((err) => setError(err.message || "Could not load tags."));
  }, []);

  const [form, setForm] = useState({
  name: "",
  mountain_range: "",
  trail_type: "loop",
  difficulty: "easy",
  length_km: "",
  total_ascent_m: "",
  highest_point_m: "",
  highest_point_latitude: "",
  highest_point_longitude: "",
  recommended_season: "spring",
  start_time_of_day: "morning",
  estimated_duration_min: "",
  recommended_group_size: "",
  route_description: "",
  required_equipment: "",
  tag_ids: [],
  });
  
  function handleSubmit(e) {
  e.preventDefault();
  const formData = new FormData(e.target.form);
  const data = Object.fromEntries(formData);
  data.tag_ids = formData.getAll("tag_ids").map(Number);
  ["length_km", "total_ascent_m", "highest_point_m", "highest_point_latitude", "highest_point_longitude", "estimated_duration_min", "recommended_group_size"]
    .forEach((key) => { data[key] = data[key] === "" ? null : Number(data[key]); });

  const file = formData.get("image");
  delete data.image;

  if (file.size > 0) {
    uploadImage(file)
      .then((imageId) => addTrail({ ...data, image_id: imageId }))
      .then(() => navigate("/trails"))
      .catch((err) => setError(err.message || "Could not save the trail."));
  } else {
    addTrail(data)
      .then(() => navigate("/trails"))
      .catch((err) => setError(err.message || "Could not save the trail."));
  }
}

  return (
    <div className="trails-page trail-form-page">
      <h1 className="trail-form-title">Add trail</h1>
      {error && <p className="trails-error">{error}</p>}

      <form className="trail-form">
        {/* leva kolona: sva polja sa podacima o stazi */}
        <div className="trail-form-card">
          <h2 className="trail-form-section">Basic info</h2>
          <div className="trail-form-row">
            <label className="trail-form-field trail-form-field-wide">
              Name
              <input type="text" name="name" />
            </label>
            <label className="trail-form-field">
              Mountain range
              <input type="text" name="mountain_range" />
            </label>
          </div>
          <div className="trail-form-row">
            <label className="trail-form-field">
              Trail type
              <select name="trail_type">
                <option value="loop">Loop</option>
                <option value="one_way">One way</option>
                <option value="summit_climb">Summit climb</option>
                <option value="ridge">Ridge</option>
                <option value="riverside">Riverside</option>
              </select>
            </label>
            <label className="trail-form-field">
              Difficulty
              <select name="difficulty">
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
              <input type="number" name="length_km" step="0.01" />
            </label>
            <label className="trail-form-field">
              Total ascent (m)
              <input type="number" name="total_ascent_m" />
            </label>
            <label className="trail-form-field">
              Highest point (m)
              <input type="number" name="highest_point_m" />
            </label>
          </div>
          <div className="trail-form-row">
            <label className="trail-form-field">
              Latitude
              <input type="number" name="highest_point_latitude" step="any" />
            </label>
            <label className="trail-form-field">
              Longitude
              <input type="number" name="highest_point_longitude" step="any" />
            </label>
          </div>

          <h2 className="trail-form-section">Planning</h2>
          <div className="trail-form-row">
            <label className="trail-form-field">
              Season
              <select name="recommended_season">
                <option value="spring">Spring</option>
                <option value="summer">Summer</option>
                <option value="autumn">Autumn</option>
                <option value="winter">Winter</option>
                <option value="year_round">Year round</option>
              </select>
            </label>
            <label className="trail-form-field">
              Start time
              <select name="start_time_of_day">
                <option value="morning">Morning</option>
                <option value="noon">Noon</option>
                <option value="afternoon">Afternoon</option>
              </select>
            </label>
            <label className="trail-form-field">
              Duration (min)
              <input type="number" name="estimated_duration_min" />
            </label>
            <label className="trail-form-field">
              Group size
              <input type="number" name="recommended_group_size" />
            </label>
          </div>

          <h2 className="trail-form-section">Details</h2>
          <div className="trail-form-row">
            <label className="trail-form-field">
              Route description
              <textarea name="route_description" rows="5" />
            </label>
            <label className="trail-form-field">
              Required equipment
              <textarea name="required_equipment" rows="5" />
            </label>
          </div>
        </div>

        {/* desna kolona: slika, oznake i dugmad */}
        <div className="trail-form-card">
          <h2 className="trail-form-section">Image</h2>
          <input type="file" name="image" accept="image/*" />

          {/* po jedan kvadratic za svaku oznaku sa backenda */}
          <h2 className="trail-form-section">Tags</h2>
          <div className="trail-form-tags">
            {tags.map((tag) => (
              <label key={tag.id}>
                <input type="checkbox" name="tag_ids" value={tag.id} /> {tag.name.replaceAll("_", " ")}
              </label>
            ))}
          </div>

          <div className="trail-form-actions">
            <Link to="/trails" className="trails-button">Cancel</Link>
            {/* type="button" dok ne dodamo logiku za cuvanje */}
            <button type="button" className="trails-button trails-button-primary" onClick={handleSubmit}>Save trail</button>
          </div>
        </div>
      </form>
    </div>
  );
}
