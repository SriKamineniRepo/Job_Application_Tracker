const BASE = "/api/applications";

async function request(url, options = {}) {
  const res = await fetch(url, {
    headers: { "Content-Type": "application/json" },
    ...options,
  });
  if (!res.ok) {
    let message = `Request failed (${res.status})`;
    try {
      const body = await res.json();
      if (typeof body.detail === "string") message = body.detail;
      else if (Array.isArray(body.detail))
        message = body.detail.map((d) => `${d.loc.slice(1).join(".")}: ${d.msg}`).join("; ");
    } catch {
      /* keep default message */
    }
    throw new Error(message);
  }
  return res.status === 204 ? null : res.json();
}

export const listApplications = ({ status, q } = {}) => {
  const params = new URLSearchParams();
  if (status) params.set("status", status);
  if (q) params.set("q", q);
  const query = params.toString();
  return request(query ? `${BASE}?${query}` : BASE);
};

export const createApplication = (data) =>
  request(BASE, { method: "POST", body: JSON.stringify(data) });

export const updateApplication = (id, data) =>
  request(`${BASE}/${id}`, { method: "PUT", body: JSON.stringify(data) });

export const patchApplication = (id, data) =>
  request(`${BASE}/${id}`, { method: "PATCH", body: JSON.stringify(data) });

export const deleteApplication = (id) => request(`${BASE}/${id}`, { method: "DELETE" });
