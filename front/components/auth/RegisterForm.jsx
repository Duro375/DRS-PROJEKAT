import { useState } from "react";
import { Link, useNavigate } from "react-router-dom";
import logo from "../../src/logo.png";

const API_URL = "/api/register";
const currentDate = new Date();
const TODAY = [
  currentDate.getFullYear(),
  String(currentDate.getMonth() + 1).padStart(2, "0"),
  String(currentDate.getDate()).padStart(2, "0"),
].join("-");

export function RegisterForm() {
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState("");
  const [firstName, setFirstName] = useState("");
  const [lastName, setLastName] = useState("");
  const [email, setEmail] = useState("");
  const [birthDate, setBirthDate] = useState("");
  const [gender, setGender] = useState("");
  const [country, setCountry] = useState("");
  const [address, setAddress] = useState("");
  const [password, setPassword] = useState("");
  const [confirmPassword, setConfirmPassword] = useState("");
  const navigate = useNavigate();

  async function handleRegister(event) {
    event.preventDefault();
    setError("");

    const values = [
      firstName,
      lastName,
      email,
      birthDate,
      gender,
      country,
      address,
      password,
      confirmPassword,
    ];
    if (values.some((value) => !value.trim())) {
      setError("All fields must be filled out");
      return;
    }

    const [street, streetNumber] = address.split(",").map((part) => part.trim());
    if (!street || !streetNumber || address.split(",").length !== 2) {
      setError("Address must be in the format: Street, Number");
      return;
    }

    if (birthDate > TODAY) {
      setError("Date of birth cannot be in the future");
      return;
    }

    if (password !== confirmPassword) {
      setError("Passwords do not match");
      return;
    }

    if (password.length < 8) {
      setError("Password must be at least 8 characters");
      return;
    }

    const user = {
      first_name: firstName.trim(),
      last_name: lastName.trim(),
      email: email.trim(),
      password,
      birth_date: birthDate,
      gender,
      country: country.trim(),
      street,
      street_number: streetNumber,
    };

    setLoading(true);
    try {
      const response = await fetch(API_URL, {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify(user),
      });
      const data = await response.json();

      if (!response.ok) {
        setError(data.message || `Registration failed (${response.status})`);
        return;
      }

      if (!data.token) {
        setError("Registration succeeded but the server did not return a token");
        return;
      }

      localStorage.setItem("token", data.token);
      navigate("/");
    } catch {
    setError("The server is unavailable.");
    } finally {
      setLoading(false);
    }
  }

  return (
    <div className="register-page">
      <div className="register-wrapper">
        <div className="header">
          <div className="logoBox">
            <img src={logo} className="logo" alt="PR Hiking logo" />
          </div>
          <h1 className="title">Register</h1>
          <p className="subtitle">Create a new account</p>
        </div>

        {error && (
          <div className="error" role="alert">
            {error}
          </div>
        )}

        <form className="form" onSubmit={handleRegister}>
          <div className="grid">
            <div className="field">
              <label className="label" htmlFor="fname">First Name</label>
              <input
                type="text"
                id="fname"
                required
                className="input"
                placeholder="John"
                value={firstName}
                onChange={(event) => setFirstName(event.target.value)}
              />
            </div>
            <div className="field">
              <label className="label" htmlFor="lname">Last Name</label>
              <input
                type="text"
                id="lname"
                required
                className="input"
                placeholder="Kaisen"
                value={lastName}
                onChange={(event) => setLastName(event.target.value)}
              />
            </div>
            <div className="full">
              <label className="label" htmlFor="email">E-mail</label>
              <input
                type="email"
                id="email"
                required
                className="input"
                placeholder="your_email@example.com"
                value={email}
                onChange={(event) => setEmail(event.target.value)}
              />
            </div>
            <div className="field">
              <label className="label" htmlFor="birthDate">Date of Birth</label>
              <input
                type="date"
                id="birthDate"
                max={TODAY}
                required
                className="input"
                value={birthDate}
                onChange={(event) => setBirthDate(event.target.value)}
              />
            </div>
            <div className="field">
              <label className="label" htmlFor="gender">Gender</label>
              <select
                className="select-input"
                id="gender"
                required
                value={gender}
                onChange={(event) => setGender(event.target.value)}
              >
                <option value="">Select Gender</option>
                <option value="M">Male</option>
                <option value="F">Female</option>
                <option value="O">Other</option>
              </select>
            </div>
            <div className="field">
              <label className="label" htmlFor="country">Country/State</label>
              <input
                type="text"
                id="country"
                required
                className="input"
                placeholder="Serbia"
                value={country}
                onChange={(event) => setCountry(event.target.value)}
              />
            </div>
            <div className="field">
              <label className="label" htmlFor="address">Address (Street, Number)</label>
              <input
                type="text"
                id="address"
                required
                className="input"
                placeholder="Knez Mihailova, 12"
                value={address}
                onChange={(event) => setAddress(event.target.value)}
              />
            </div>
            <div className="full">
              <label className="label" htmlFor="password">Password</label>
              <input
                type="password"
                id="password"
                minLength={8}
                required
                className="input"
                placeholder="At least 8 characters"
                value={password}
                onChange={(event) => setPassword(event.target.value)}
              />
            </div>
            <div className="full">
              <label className="label" htmlFor="confirmPassword">Confirm Password</label>
              <input
                type="password"
                id="confirmPassword"
                minLength={8}
                required
                className="input"
                placeholder="Re-enter your password"
                value={confirmPassword}
                onChange={(event) => setConfirmPassword(event.target.value)}
              />
            </div>
            <div className="full">
              <button type="submit" className="submit register-submit" disabled={loading}>
                {loading ? "Registering..." : "Register"}
              </button>
            </div>
          </div>
        </form>

        <p className="footer">
          Already have an account? <Link to="/login" className="link">Log in</Link>
        </p>
      </div>
    </div>
  );
}
