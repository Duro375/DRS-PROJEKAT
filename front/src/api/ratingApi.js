import { authHeaders } from "./request";

const TRAILS_API = "/api/trails";

export async function rateTrail(trailId, rating) {
    const response = await fetch(`${TRAILS_API}/${trailId}/rating`, {
        method: "POST",
        headers: { ...authHeaders(), "Content-Type": "application/json" },
        body: JSON.stringify({ rating }),
    });
    const data = await response.json();
    if (!response.ok) {
        throw new Error(data.message);
    }
    return data.message;
}

export async function getAverageRating(trailId) {
    const response = await fetch(`${TRAILS_API}/${trailId}/rating`, { headers: authHeaders() });
    const data = await response.json();
    if (!response.ok) {
        throw new Error(data.message);
    }
    return data.average;
}