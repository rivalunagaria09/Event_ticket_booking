import { useCallback, useEffect, useState } from "react";
import { api } from "../api.js";
import Alert from "../components/Alert.jsx";
import BookModal from "../components/BookModal.jsx";
import EventCard from "../components/EventCard.jsx";

const EMPTY_FILTERS = { q: "", venue: "", category: "", date_from: "", date_to: "", min_price: "", max_price: "" };

export default function Events() {
  const [filters, setFilters] = useState(EMPTY_FILTERS);
  const [events, setEvents] = useState([]);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState("");
  const [notice, setNotice] = useState("");
  const [booking, setBooking] = useState(null);

  const load = useCallback(async (active) => {
    setLoading(true);
    setError("");
    try {
      setEvents(await api("/events/search", { params: active }));
    } catch (e) {
      setError(e.message);
    } finally {
      setLoading(false);
    }
  }, []);

  useEffect(() => { load(EMPTY_FILTERS); }, [load]);

  const set = (k) => (e) => setFilters({ ...filters, [k]: e.target.value });

  return (
    <>
      <h1 className="mb-1 text-2xl font-extrabold">Upcoming events</h1>
      <p className="mb-5 text-sm text-slate-500">Find something fun and book your seats.</p>

      <form onSubmit={(e) => { e.preventDefault(); load(filters); }}
            className="mb-6 grid gap-3 rounded-2xl border border-slate-200 bg-white p-4 shadow-sm sm:grid-cols-2 lg:grid-cols-4">
        <input className="input" placeholder="Search by name" aria-label="Name" value={filters.q} onChange={set("q")} />
        <input className="input" placeholder="Venue" aria-label="Venue" value={filters.venue} onChange={set("venue")} />
        <select className="input" aria-label="Category" value={filters.category} onChange={set("category")}>
          <option value="">All categories</option>
          {["concert", "conference", "sports", "theatre"].map((c) => <option key={c} value={c}>{c}</option>)}
        </select>
        <div className="flex gap-2">
          <input className="input" type="number" min="0" placeholder="Min ₹" aria-label="Minimum price" value={filters.min_price} onChange={set("min_price")} />
          <input className="input" type="number" min="0" placeholder="Max ₹" aria-label="Maximum price" value={filters.max_price} onChange={set("max_price")} />
        </div>
        <label className="text-xs text-slate-500">From <input className="input" type="date" value={filters.date_from} onChange={set("date_from")} /></label>
        <label className="text-xs text-slate-500">To <input className="input" type="date" value={filters.date_to} onChange={set("date_to")} /></label>
        <div className="flex items-end gap-2 lg:col-span-2 lg:justify-end">
          <button type="button" className="btn btn-ghost" onClick={() => { setFilters(EMPTY_FILTERS); load(EMPTY_FILTERS); }}>Reset</button>
          <button className="btn btn-primary">Search</button>
        </div>
      </form>

      <Alert kind="success">{notice}</Alert>
      <Alert>{error}</Alert>

      {loading ? (
        <p className="text-slate-500">Loading events...</p>
      ) : events.length === 0 ? (
        <p className="rounded-xl border border-dashed border-slate-300 p-10 text-center text-slate-500">No events match your search.</p>
      ) : (
        <div className="grid gap-5 sm:grid-cols-2 lg:grid-cols-3">
          {events.map((ev) => <EventCard key={ev.id} event={ev} onBook={setBooking} />)}
        </div>
      )}

      {booking && (
        <BookModal event={booking} onClose={() => setBooking(null)}
          onBooked={(msg) => { setBooking(null); setNotice(msg); load(filters); }} />
      )}
    </>
  );
}
