import { useEffect, useState } from "react";
import { api, formatDate, money } from "../api.js";
import Alert from "../components/Alert.jsx";

const STATUS = { confirmed: "bg-emerald-100 text-emerald-700", cancelled: "bg-slate-200 text-slate-600" };

export default function MyBookings() {
  const [bookings, setBookings] = useState(null);
  const [error, setError] = useState("");
  const [notice, setNotice] = useState("");

  const load = () => api("/bookings/me").then(setBookings).catch((e) => setError(e.message));
  useEffect(() => { load(); }, []);

  async function cancel(b) {
    if (!window.confirm(`Cancel your booking for ${b.event_name}?`)) return;
    setError(""); setNotice("");
    try {
      await api(`/bookings/${b.id}/cancel`, { method: "POST" });
      setNotice("Booking cancelled. Your tickets were returned.");
      load();
    } catch (e) {
      setError(e.message);
    }
  }

  return (
    <>
      <h1 className="mb-5 text-2xl font-extrabold">My bookings</h1>
      <Alert kind="success">{notice}</Alert>
      <Alert>{error}</Alert>
      {bookings === null ? <p className="text-slate-500">Loading...</p> : bookings.length === 0 ? (
        <p className="rounded-xl border border-dashed border-slate-300 p-10 text-center text-slate-500">You have no bookings yet.</p>
      ) : (
        <div className="space-y-3">
          {bookings.map((b) => (
            <div key={b.id} className="flex flex-wrap items-center justify-between gap-3 rounded-2xl border border-slate-200 bg-white p-4 shadow-sm">
              <div>
                <h3 className="font-bold">{b.event_name} <span className={`ml-2 rounded-full px-2 py-0.5 text-xs font-semibold capitalize ${STATUS[b.status]}`}>{b.status}</span></h3>
                <p className="text-sm text-slate-500">📍 {b.event_venue} · 🗓️ {formatDate(b.event_date_time)}</p>
                <p className="text-sm text-slate-500">{b.tickets} ticket(s) · {money(b.total_price)} · booked {formatDate(b.booked_at)}</p>
              </div>
              {b.can_cancel && <button className="btn btn-danger" onClick={() => cancel(b)}>Cancel</button>}
            </div>
          ))}
        </div>
      )}
    </>
  );
}
