import { FormEvent, useCallback, useEffect, useState } from "react";
import { parcelApi } from "./services/api";
import type { Parcel, ParcelStatus } from "./types";

const statuses: ParcelStatus[] = ["PENDING", "PACKED", "SHIPPED", "DELIVERED", "CANCELLED"];

function nextOptions(status: ParcelStatus): ParcelStatus[] {
  if (status === "PENDING") return ["PACKED", "CANCELLED"];
  if (status === "PACKED") return ["SHIPPED", "CANCELLED"];
  if (status === "SHIPPED") return ["DELIVERED"];
  return [];
}

export default function App() {
  const [parcels, setParcels] = useState<Parcel[]>([]);
  const [page, setPage] = useState(1);
  const [pages, setPages] = useState(0);
  const [total, setTotal] = useState(0);
  const [filter, setFilter] = useState("");
  const [loading, setLoading] = useState(false);
  const [saving, setSaving] = useState(false);
  const [notice, setNotice] = useState<{ type: "success" | "error"; text: string } | null>(null);
  const [form, setForm] = useState({
    tracking_number: "", sender_name: "", receiver_name: "", destination: ""
  });

  const loadParcels = useCallback(async () => {
    setLoading(true);
    try {
      const result = await parcelApi.list(page, 10, filter);
      setParcels(result.items);
      setPages(result.pages);
      setTotal(result.total);
    } catch (error) {
      setNotice({ type: "error", text: error instanceof Error ? error.message : "Could not load parcels" });
    } finally {
      setLoading(false);
    }
  }, [page, filter]);

  useEffect(() => { void loadParcels(); }, [loadParcels]);

  async function handleCreate(event: FormEvent<HTMLFormElement>) {
    event.preventDefault();
    setSaving(true);
    setNotice(null);
    try {
      await parcelApi.create(form);
      setForm({ tracking_number: "", sender_name: "", receiver_name: "", destination: "" });
      setPage(1);
      setNotice({ type: "success", text: "Parcel created successfully." });
      if (page === 1) await loadParcels();
    } catch (error) {
      setNotice({ type: "error", text: error instanceof Error ? error.message : "Could not create parcel" });
    } finally {
      setSaving(false);
    }
  }

  async function handleStatusChange(id: number, status: ParcelStatus) {
    setNotice(null);
    try {
      await parcelApi.updateStatus(id, status);
      setNotice({ type: "success", text: `Parcel #${id} status updated to ${status}.` });
      await loadParcels();
    } catch (error) {
      setNotice({ type: "error", text: error instanceof Error ? error.message : "Could not update status" });
    }
  }

  async function handleDelete(id: number) {
  const confirmed = window.confirm(
    "Are you sure you want to delete this parcel?"
  );

  if (!confirmed) return;

  try {
    await parcelApi.delete(id);

    setNotice({
      type: "success",
      text: `Parcel #${id} deleted successfully.`,
    });

    await loadParcels();
  } catch (error) {
    setNotice({
      type: "error",
      text: error instanceof Error
        ? error.message
        : "Failed to delete parcel",
    });
  }
}

  return (
    <main className="container">
      <header className="topbar">
        <div>
          <p className="eyebrow">LOGISTICS MANAGEMENT</p>
          <h1>Parcel Management</h1>
          <p className="subtitle">Create, track and manage parcel deliveries.</p>
        </div>
        <div className="total-card"><strong>{total}</strong><span>Total parcels</span></div>
      </header>

      {notice && <div className={`notice ${notice.type}`} role="alert">{notice.text}</div>}

      <section className="panel">
        <div className="section-heading">
          <div><h2>Create a parcel</h2><p>Add a new shipment to the system.</p></div>
        </div>
        <form className="parcel-form" onSubmit={handleCreate}>
          <label>Tracking number<input required value={form.tracking_number} onChange={e => setForm({...form, tracking_number: e.target.value})} placeholder="e.g. TH-2026-0001" /></label>
          <label>Sender name<input required value={form.sender_name} onChange={e => setForm({...form, sender_name: e.target.value})} placeholder="Sender" /></label>
          <label>Receiver name<input required value={form.receiver_name} onChange={e => setForm({...form, receiver_name: e.target.value})} placeholder="Receiver" /></label>
          <label className="wide">Destination<input required value={form.destination} onChange={e => setForm({...form, destination: e.target.value})} placeholder="City, province or full address" /></label>
          <div className="form-action"><button disabled={saving}>{saving ? "Creating..." : "＋ Create parcel"}</button></div>
        </form>
      </section>

      <section className="panel">
        <div className="section-heading table-heading">
          <div><h2>Parcel list</h2><p>Manage shipment progress and status.</p></div>
          <label className="filter">Filter by status
            <select value={filter} onChange={e => { setFilter(e.target.value); setPage(1); }}>
              <option value="">All statuses</option>
              {statuses.map(status => <option key={status} value={status}>{status}</option>)}
            </select>
          </label>
        </div>

        <div className="table-wrap">
          <table>
            <thead><tr>
              <th>Tracking number</th><th>Sender</th><th>Receiver</th><th>Destination</th><th>Status</th><th>Update status</th>
            </tr></thead>
            <tbody>
              {loading ? <tr><td colSpan={6} className="empty">Loading parcels...</td></tr> :
                parcels.length === 0 ? <tr><td colSpan={6} className="empty">No parcels found.</td></tr> :
                parcels.map(parcel => (
                  <tr key={parcel.id}>
                    <td><strong>{parcel.tracking_number}</strong><small>#{parcel.id}</small></td>
                    <td>{parcel.sender_name}</td>
                    <td>{parcel.receiver_name}</td>
                    <td>{parcel.destination}</td>
                    <td><span className={`status ${parcel.status.toLowerCase()}`}>{parcel.status}</span></td>
                    <td>
                      {nextOptions(parcel.status).length === 0 ? <span className="muted">Final status</span> :
                        <select aria-label={`Update ${parcel.tracking_number}`} defaultValue=""
                          onChange={e => { if (e.target.value) void handleStatusChange(parcel.id, e.target.value as ParcelStatus); }}>
                          <option value="" disabled>Select action</option>
                          {nextOptions(parcel.status).map(status => <option key={status} value={status}>{status}</option>)}
                        </select>}
                    </td>
                  </tr>
                ))}
            </tbody>
          </table>
        </div>
        <div className="pagination">
          <span>Page {pages === 0 ? 0 : page} of {pages} · {total} records</span>
          <div>
            <button className="secondary" disabled={page <= 1 || loading} onClick={() => setPage(p => p - 1)}>Previous</button>
            <button className="secondary" disabled={page >= pages || loading} onClick={() => setPage(p => p + 1)}>Next</button>
          </div>
        </div>
      </section>
      <footer>Parcel Management · React + FastAPI + PostgreSQL + Redis</footer>
    </main>
  );
}
