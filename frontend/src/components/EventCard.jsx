import { formatDate, hasStarted, money } from "../api.js";

const BADGE = {
  concert: "bg-pink-100 text-pink-700", conference: "bg-sky-100 text-sky-700",
  sports: "bg-emerald-100 text-emerald-700", theatre: "bg-amber-100 text-amber-700",
};

export default function EventCard({ event, onBook }) {
  const started = hasStarted(event.date_time);
  const soldOut = event.available_seats === 0;
  const label = started ? "Event started" : soldOut ? "Sold out" : "Book";
  return (
    <article className="flex flex-col rounded-2xl border border-slate-200 bg-white p-5 shadow-sm transition hover:shadow-md">
      <div className="flex items-start justify-between gap-2">
        <h3 className="text-lg font-bold leading-tight">{event.name}</h3>
        <span className={`rounded-full px-2.5 py-0.5 text-xs font-semibold capitalize ${BADGE[event.category.toLowerCase()] || "bg-slate-100 text-slate-700"}`}>{event.category}</span>
      </div>
      <p className="mt-1 text-xs text-slate-400">Code: {event.event_code}</p>
      <dl className="mt-3 space-y-1 text-sm text-slate-600">
        <div>📍 {event.venue}</div>
        <div>🗓️ {formatDate(event.date_time)}</div>
        <div>💺 {soldOut ? "No seats left" : `${event.available_seats} seats left`}</div>
      </dl>
      <div className="mt-auto flex items-center justify-between pt-4">
        <span className="text-xl font-extrabold text-indigo-700">{money(event.ticket_price)}</span>
        <button className="btn btn-primary" disabled={started || soldOut} onClick={() => onBook(event)}>{label}</button>
      </div>
    </article>
  );
}
