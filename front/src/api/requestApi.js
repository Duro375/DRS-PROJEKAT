import { authHeaders } from "./request";

const REQUESTS_API = "/api/request";

export async function getRequests() {
    const response = await fetch(REQUESTS_API, { headers: authHeaders() });
    const data = await response.json();
    if (!response.ok) {
        throw new Error(data.message || `Failed to load requests (${response.status}).`);
    }

    return data;
}

export async function decideRequest(email, decision, reason) {
    const response = await fetch(`${REQUESTS_API}/decision`, {
        method: "POST",
        headers: {
            ...authHeaders(),
            "Content-Type": "application/json",
        },
        body: JSON.stringify({ email, decision, reason }),
    });
    const data = await response.json();
    if (!response.ok) {
        throw new Error(data.message || `Failed to process request (${response.status}).`);
    }

    return data;
}