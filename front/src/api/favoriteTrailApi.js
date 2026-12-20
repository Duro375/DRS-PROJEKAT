import { authHeaders } from "./request";

const TRAILS_API = "/api/trails";

export async function addFavorite(trailId) {
    const response = await fetch(`${TRAILS_API}/${trailId}/favorite`, {
        method: "POST",
        headers: authHeaders(),
    });
    const data = await response.json();
    if (!response.ok) {
        throw new Error(data.message);
    }
    return data.message;
}

export async function removeFavorite(trailId) {
    const response = await fetch(`${TRAILS_API}/${trailId}/favorite`, {
        method: "DELETE",
        headers: authHeaders(),
    });
    const data = await response.json();
    if (!response.ok) {
        throw new Error(data.message);
    }
    return data.message;
}

export async function getFavorites() {
    const response = await fetch(`${TRAILS_API}/favorites`, { headers: authHeaders() });
    const data = await response.json();
    if (!response.ok) {
        throw new Error(data.message);
    }
    return data.favorites;
}