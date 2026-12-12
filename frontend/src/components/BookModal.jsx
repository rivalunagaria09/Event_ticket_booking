import { useState } from "react";
import { api, formatDate, money } from "../api.js";
import Alert from "./Alert.jsx";

// Lets the user pick how many tickets to book for one event.
export default function BookModal({ event, onClose, onBooked }) {
  const [tickets, setTickets] = useState(1);
  const [error, setError] = useState("");
  const [busy, setBusy] = useState(false);
  const valid = Number.isInteger(tickets) && tickets >= 1 && tickets <= event.available_seats;

  async function confirm() {
    setBusy(true);
    setError("");
    try {
      await api(`/events/${event.id}/book`, { method: "POST", body: { tickets } });
      onBooked(`Booked ${tickets} ticket(s) for ${event.name}!`);
    } catch (e) {
      setError(e.message);
    } finally {
      setBusy(false);
    }
  }

  return (
    <div className="fixed inset-0 z-10 flex items-center justify-center bg-slate-900/50 p-4" onClick={onClose}>
      <div className="w-full max-w-sm rounded-2xl bg-white p-6 shadow-xl" onClick={(e) => e.stopPropagation()}>
        <h2 className="text-lg font-bold">Book tickets</h2>
        <p className="mt-1 text-sm text-slate-500">{event.name} · {formatDate(event.date_time)}</p>
        <div className="mt-4">
          <Alert>{error}</Alert>
          <label className="mb-1 block text-sm font-medium" htmlFor="tickets">Number of tickets (max {event.available_seats})</label>
          <input id="tickets" type="number" min="1" max={event.available_seats} step="1" className="input"
                 value={Number.isNaN(tickets) ? "" : tickets} onChange={(e) => setTickets(parseInt(e.target.value, 10))} />
          <p className="mt-3 text-sm">Total: <strong>{valid ? money(tickets * event.ticket_price) : "-"}</strong></p>
        </div>
        <div className="mt-5 flex justify-end gap-2">
          <button className="btn btn-ghost" onClick={onClose}>Close</button>
          <button className="btn btn-primary" disabled={!valid || busy} onClick={confirm}>{busy ? "Booking..." : "Confirm booking"}</button>
        </div>
      </div>
    </div>
  );
}
