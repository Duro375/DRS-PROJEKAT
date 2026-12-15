import { useState } from "react";
import logo from "../../src/logo.png";


export function LoginForm(/*za pocetak prazno*/) {
    const [error, setError] = useState("");
    const [username, setUsername] = useState("");
    const [password, setPassword] = useState("");

  return (
    <div class="wrapper">
      <div class="header">
        <div class="logoBox">
          <img src={logo} class="logo"/>
        </div>
        <h1 class="title">Welcome back</h1>
        <p class="subtitle">Sign in to your account</p>
      </div>
    {error && (
        <div class="error">
          {error}
        </div>
      )}

      <form class="form">
        <div>
          <label class="label">Username</label>
          <input type="text" value={username} onChange={e => setUsername(e.target.value)} required
            class="input"
            placeholder="your_username" />
        </div>
        <div>
          <label class="label">Password</label>
          <input type="password" value={password} onChange={e => setPassword(e.target.value)} required
            class="input"
            placeholder="••••••••" />
        </div>
        <button type="submit"
          class="submit">
          Sign in
        </button>
      </form>

      <p class="footer">
        Don't have an account?{" "}
        <a href="/register" class="link">Create one</a>
      </p>
      
    </div>
  );
}