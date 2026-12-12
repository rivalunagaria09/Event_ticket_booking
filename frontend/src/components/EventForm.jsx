import { useState } from "react";
import { fromLocalInput, toLocalInput } from "../api.js";

const EMPTY = { event_code: "", name: "", venue: "", category: "concert", date_time: "", ticket_price: "", available_seats: "" };

// Used for both "add event" and "edit event" (admin only).
export default function EventForm({ initial, onSubmit, onCancel, busy }) {
  const editing = Boolean(initial);
  const [form, setForm] = useState(editing ? { ...initial, date_time: toLocalInput(initial.date_time) } : EMPTY);
  const set = (k) => (e) => setForm({ ...form, [k]: e.target.value });

  function submit(e) {
    e.preventDefault();
    onSubmit({
      event_code: form.event_code, name: form.name, venue: form.venue, category: form.category,
      date_time: fromLocalInput(form.date_time),
      ticket_price: Number(form.ticket_price), available_seats: parseInt(form.available_seats, 10),
    });
  }

  const field = (label, key, props = {}) => (
    <label className="block text-sm font-medium">
      {label}
      <input className="input mt-1" required value={form[key]} onChange={set(key)} {...props} />
    </label>
  );

  return (
    <form onSubmit={submit} className="grid gap-3 sm:grid-cols-2">
      {field("Event code", "event_code")}
      {field("Name", "name")}
      {field("Venue", "venue")}
      <label className="block text-sm font-medium">Category
        <select className="input mt-1" value={form.category} onChange={set("category")}>
          {["concert", "conference", "sports", "theatre"].map((c) => <option key={c} value={c}>{c}</option>)}
        </select>
      </label>
      {field("Date & time", "date_time", { type: "datetime-local" })}
      {field("Ticket price (INR)", "ticket_price", { type: "number", min: 0, step: "0.01" })}
      {field("Seats available", "available_seats", { type: "number", min: 0, step: 1 })}
      <div className="flex items-end justify-end gap-2 sm:col-span-2">
        {onCancel && <button type="button" className="btn btn-ghost" onClick={onCancel}>Cancel</button>}
        <button className="btn btn-primary" disabled={busy}>{editing ? "Save changes" : "Add event"}</button>
      </div>
    </form>
  );
}
