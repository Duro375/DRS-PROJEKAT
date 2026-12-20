import { authHeaders } from "./request";

const TRAILS_API = "/api/trails";

export async function addComment(trailId, comment) {
    const response = await fetch(`${TRAILS_API}/${trailId}/comments`, {
        method: "POST",
        headers: { ...authHeaders(), "Content-Type": "application/json" },
        body: JSON.stringify(comment),
    });
    const data = await response.json();
    if (!response.ok) {
        throw new Error(data.message);
    }
    return data.id;
}

export async function getComments(trailId) {
    const response = await fetch(`${TRAILS_API}/${trailId}/comments`, { headers: authHeaders() });
    const data = await response.json();
    if (!response.ok) {
        throw new Error(data.message);
    }
    return data.comments;
}