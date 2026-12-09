import { useCallback, useEffect, useState } from "react";
import {
  createApplication,
  deleteApplication,
  listApplications,
  patchApplication,
  updateApplication,
} from "./api.js";

const STATUSES = ["Wishlist", "Applied", "Interview", "Offer", "Rejected"];

const EMPTY_FORM = {
  company: "",
  role: "",
  location: "",
  status: "Applied",
  applied_date: "",
  job_url: "",
  notes: "",
};

// The API expects null for empty optional fields, not empty strings.
const toPayload = (form) => ({
  ...form,
  location: form.location.trim() || null,
  applied_date: form.applied_date || null,
  job_url: form.job_url.trim() || null,
  notes: form.notes.trim() || null,
});

const toForm = (app) => ({
  company: app.company,
  role: app.role,
  location: app.location ?? "",
  status: app.status,
  applied_date: app.applied_date ?? "",
  job_url: app.job_url ?? "",
  notes: app.notes ?? "",
});

export default function App() {
  const [applications, setApplications] = useState([]);
  const [statusFilter, setStatusFilter] = useState("");
  const [search, setSearch] = useState("");
  const [form, setForm] = useState(EMPTY_FORM);
  const [editingId, setEditingId] = useState(null);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState("");

  const load = useCallback(async () => {
    try {
      setError("");
      setApplications(await listApplications({ status: statusFilter, q: search.trim() }));
    } catch (e) {
      setError(e.message);
    } finally {
      setLoading(false);
    }
  }, [statusFilter, search]);

  // Debounce so we don't call the API on every keystroke.
  useEffect(() => {
    const t = setTimeout(load, 250);
    return () => clearTimeout(t);
  }, [load]);

  const setField = (name) => (e) => setForm({ ...form, [name]: e.target.value });

  const resetForm = () => {
    setForm(EMPTY_FORM);
    setEditingId(null);
  };

  async function handleSubmit(e) {
    e.preventDefault();
    try {
      setError("");
      if (editingId) await updateApplication(editingId, toPayload(form));
      else await createApplication(toPayload(form));
      resetForm();
      await load();
    } catch (err) {
      setError(err.message);
    }
  }

  function startEdit(app) {
    setEditingId(app.id);
    setForm(toForm(app));
    window.scrollTo({ top: 0, behavior: "smooth" });
  }

  async function changeStatus(app, status) {
    try {
      setError("");
      await patchApplication(app.id, { status });
      await load();
    } catch (err) {
      setError(err.message);
    }
  }

  async function handleDelete(app) {
    if (!window.confirm(`Delete ${app.role} at ${app.company}?`)) return;
    try {
      setError("");
      await deleteApplication(app.id);
      if (editingId === app.id) resetForm();
      await load();
    } catch (err) {
      setError(err.message);
    }
  }

  return (
    <main className="container">
      <h1>Job Application Tracker</h1>
      <p className="subtitle">FastAPI + React. Create, read, update and delete your applications.</p>

      {error && (
        <div className="error" role="alert">
          {error}
        </div>
      )}

      <form className="card form" onSubmit={handleSubmit}>
        <h2>{editingId ? "Edit application" : "Add application"}</h2>
        <div className="grid">
          <label>
            Company *
            <input value={form.company} onChange={setField("company")} required maxLength={120} />
          </label>
          <label>
            Role *
            <input value={form.role} onChange={setField("role")} required maxLength={120} />
          </label>
          <label>
            Location
            <input value={form.location} onChange={setField("location")} maxLength={120} />
          </label>
          <label>
            Status
            <select value={form.status} onChange={setField("status")}>
              {STATUSES.map((s) => (
                <option key={s}>{s}</option>
              ))}
            </select>
          </label>
          <label>
            Date applied
            <input type="date" value={form.applied_date} onChange={setField("applied_date")} />
          </label>
          <label>
            Job URL
            <input
              type="url"
              value={form.job_url}
              onChange={setField("job_url")}
              placeholder="https://"
              maxLength={500}
            />
          </label>
        </div>
        <label>
          Notes
          <textarea rows={3} value={form.notes} onChange={setField("notes")} />
        </label>
        <div className="actions">
          <button type="submit" className="primary">
            {editingId ? "Save changes" : "Add application"}
          </button>
          {editingId && (
            <button type="button" onClick={resetForm}>
              Cancel
            </button>
          )}
        </div>
      </form>

      <section className="card">
        <div className="toolbar">
          <input
            type="search"
            placeholder="Search company, role or location"
            value={search}
            onChange={(e) => setSearch(e.target.value)}
          />
          <select value={statusFilter} onChange={(e) => setStatusFilter(e.target.value)}>
            <option value="">All statuses</option>
            {STATUSES.map((s) => (
              <option key={s}>{s}</option>
            ))}
          </select>
        </div>

        {loading ? (
          <p className="muted">Loading...</p>
        ) : applications.length === 0 ? (
          <p className="muted">No applications yet. Add one above.</p>
        ) : (
          <div className="table-wrap">
            <table>
              <thead>
                <tr>
                  <th>Company</th>
                  <th>Role</th>
                  <th>Location</th>
                  <th>Status</th>
                  <th>Applied</th>
                  <th></th>
                </tr>
              </thead>
              <tbody>
                {applications.map((app) => (
                  <tr key={app.id}>
                    <td>
                      {app.job_url ? (
                        <a href={app.job_url} target="_blank" rel="noreferrer">
                          {app.company}
                        </a>
                      ) : (
                        app.company
                      )}
                      {app.notes && <div className="note">{app.notes}</div>}
                    </td>
                    <td>{app.role}</td>
                    <td>{app.location ?? "-"}</td>
                    <td>
                      <select
                        className={`badge ${app.status.toLowerCase()}`}
                        value={app.status}
                        onChange={(e) => changeStatus(app, e.target.value)}
                        aria-label={`Status for ${app.company}`}
                      >
                        {STATUSES.map((s) => (
                          <option key={s}>{s}</option>
                        ))}
                      </select>
                    </td>
                    <td>{app.applied_date ?? "-"}</td>
                    <td>
                      <div className="row-actions">
                        <button onClick={() => startEdit(app)}>Edit</button>
                        <button className="danger" onClick={() => handleDelete(app)}>
                          Delete
                        </button>
                      </div>
                    </td>
                  </tr>
                ))}
              </tbody>
            </table>
          </div>
        )}
      </section>
    </main>
  );
}
