import { useEffect, useState } from "react";
import { api, formatDate, money } from "../api.js";
import Alert from "../components/Alert.jsx";
import EventForm from "../components/EventForm.jsx";

export default function Admin() {
  const [events, setEvents] = useState([]);
  const [editing, setEditing] = useState(null); // an event, "new", or null
  const [error, setError] = useState("");
  const [notice, setNotice] = useState("");
  const [busy, setBusy] = useState(false);

  const load = () => api("/events").then(setEvents).catch((e) => setError(e.message));
  useEffect(() => { load(); }, []);

  // Runs an API action, shows success/error, then refreshes the list.
  async function run(action, successMessage) {
    setBusy(true); setError(""); setNotice("");
    try {
      await action();
      setNotice(successMessage);
      setEditing(null);
      await load();
    } catch (e) {
      setError(e.message);
    } finally {
      setBusy(false);
    }
  }

  const save = (data) =>
    editing === "new"
      ? run(() => api("/events", { method: "POST", body: data }), "Event added.")
      : run(() => api(`/events/${editing.id}`, { method: "PUT", body: data }), "Event updated.");

  const remove = (ev) =>
    window.confirm(`Delete "${ev.name}"?`) && run(() => api(`/events/${ev.id}`, { method: "DELETE" }), "Event deleted.");

  function addSeats(ev) {
    const input = window.prompt(`How many seats to add to "${ev.name}"?`, "10");
    if (input === null) return;
    const seats = Number(input);
    if (!Number.isInteger(seats) || seats < 1) return setError("Please enter a whole number of at least 1.");
    run(() => api(`/events/${ev.id}/add-seats`, { method: "POST", body: { seats } }), `Added ${seats} seats.`);
  }

  return (
    <>
      <div className="mb-5 flex items-center justify-between">
        <h1 className="text-2xl font-extrabold">Manage events</h1>
        {!editing && <button className="btn btn-primary" onClick={() => setEditing("new")}>+ Add event</button>}
      </div>
      <Alert kind="success">{notice}</Alert>
      <Alert>{error}</Alert>

      {editing && (
        <div className="mb-6 rounded-2xl border border-slate-200 bg-white p-5 shadow-sm">
          <h2 className="mb-3 font-bold">{editing === "new" ? "Add a new event" : `Edit: ${editing.name}`}</h2>
          <EventForm initial={editing === "new" ? null : editing} busy={busy} onSubmit={save} onCancel={() => setEditing(null)} />
        </div>
      )}

      <div className="overflow-x-auto rounded-2xl border border-slate-200 bg-white shadow-sm">
        <table className="w-full text-left text-sm">
          <thead className="bg-slate-100 text-xs uppercase text-slate-500">
            <tr><th className="p-3">Code</th><th className="p-3">Event</th><th className="p-3">When</th><th className="p-3">Price</th><th className="p-3">Seats</th><th className="p-3 text-right">Actions</th></tr>
          </thead>
          <tbody>
            {events.length === 0 && <tr><td colSpan="6" className="p-6 text-center text-slate-500">No upcoming events.</td></tr>}
            {events.map((ev) => (
              <tr key={ev.id} className="border-t border-slate-100">
                <td className="p-3 font-mono text-xs">{ev.event_code}</td>
                <td className="p-3"><div className="font-semibold">{ev.name}</div><div className="text-xs text-slate-500">{ev.venue} · {ev.category}</div></td>
                <td className="p-3">{formatDate(ev.date_time)}</td>
                <td className="p-3">{money(ev.ticket_price)}</td>
                <td className="p-3">{ev.available_seats}</td>
                <td className="space-x-2 p-3 text-right whitespace-nowrap">
                  <button className="btn btn-ghost !px-2 !py-1" onClick={() => addSeats(ev)}>+ Seats</button>
                  <button className="btn btn-ghost !px-2 !py-1" onClick={() => setEditing(ev)}>Edit</button>
                  <button className="btn btn-danger !px-2 !py-1" onClick={() => remove(ev)}>Delete</button>
                </td>
              </tr>
            ))}
          </tbody>
        </table>
      </div>
    </>
  );
}
