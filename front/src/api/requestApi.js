import { authHeaders } from "./request";

const TRAILS_API = "/api/request";

export async function getRequests() {
    const response = await fetch(`${TRAILS_API}`, { headers: authHeaders() });
    const data = await response.json();
    if (!response.ok) {
        throw new Error(data.message);
    }

    return data;
}