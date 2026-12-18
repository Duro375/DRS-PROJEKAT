const VALID_ROLES = new Set(["admin", "author", "reader"]);
// Pomocna funkcija za dobijanje informacija o autentifikaciji korisnika iz localStorage-a - da li je autorizovan i njegov role
export function getAuthInfo() {
  const token = localStorage.getItem("token");
  if (!token) {
    return { isAuthenticated: false, role: null };
  }

  try {
    const payload = token.split(".")[1];
    if (!payload) {
      return { isAuthenticated: false, role: null };
    }

    const base64 = payload.replace(/-/g, "+").replace(/_/g, "/");
    const claims = JSON.parse(
      atob(base64.padEnd(Math.ceil(base64.length / 4) * 4, "="))
    );
    const role = VALID_ROLES.has(claims.role) ? claims.role : null;
    const isAuthenticated =
      typeof claims.exp === "number" &&
      claims.exp * 1000 > Date.now() &&
      role !== null;

    return { isAuthenticated, role: isAuthenticated ? role : null };
  } catch {
    return { isAuthenticated: false, role: null };
  }
}
