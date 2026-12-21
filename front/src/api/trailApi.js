import { authHeaders } from "./request";

const TRAILS_API = "/api/trails";

export async function getTrails() {
  const response = await fetch(TRAILS_API, { headers: authHeaders() });
  const data = await response.json();
  if (!response.ok) {
    throw new Error(data.message);
  }
  return data.trails;
}

export async function addTrail(trail) {
    const response = await fetch(TRAILS_API, {
        method: "POST",
        headers: { ...authHeaders(), "Content-Type": "application/json" },
        body: JSON.stringify(trail),
    });
    const data = await response.json();
    if(!response.ok) {
        throw new Error(data.message);
    }
    return data.id;
}

export async function updateTrail(id,trail) {
    const response = await fetch(`${TRAILS_API}/${id}`, {
        method: "PUT",
        headers: { ...authHeaders(), "Content-Type" : "application/json" },
        body: JSON.stringify(trail),
    });
    const data = await response.json();
    if(!response.ok) {
        throw new Error(data.message);
    }
    return data.id;
}

export async function deleteTrail(id) {
    const response = await fetch(`${TRAILS_API}/${id}`, {
        method: "DELETE",
        headers: { ...authHeaders()},
    })
    const data = await response.json();
    if(!response.ok) {
        throw new Error(data.message);
    }
    return data.id;
}

export async function getTrailById(id){
    const response = await fetch(`${TRAILS_API}/${id}`, { headers: authHeaders() });
    const data = await response.json();
    if(!response.ok) {
        throw new Error(data.message);
    }
    return data;
}

export async function getTags() {
    const response = await fetch(`${TRAILS_API}/tags`, { headers: authHeaders() });
    const data = await response.json();
    if (!response.ok) {
        throw new Error(data.message);
    }
    return data.tags;
}

export async function uploadImage(file) {
    const formData = new FormData();
    formData.append("image", file);
    const response = await fetch(`${TRAILS_API}/upload`, {
        method: "POST",
        headers: { ...authHeaders()},
        body: formData
    })
    const data = await response.json();
    if(!response.ok) {
        throw new Error(data.message);
    }
    return data.image_id;
}