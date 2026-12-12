import { useState } from "react";
import { Link, useNavigate } from "react-router-dom";
import Alert from "../components/Alert.jsx";

// Shared layout for the login and registration pages.
export default function AuthForm({ title, fields, submitLabel, onSubmit, footer }) {
  const [values, setValues] = useState({});
  const [error, setError] = useState("");
  const [busy, setBusy] = useState(false);
  const navigate = useNavigate();

  async function handle(e) {
    e.preventDefault();
    setBusy(true);
    setError("");
    try {
      await onSubmit(values);
      navigate("/");
    } catch (err) {
      setError(err.message);
    } finally {
      setBusy(false);
    }
  }

  return (
    <div className="mx-auto mt-10 max-w-md rounded-2xl border border-slate-200 bg-white p-8 shadow-sm">
      <h1 className="mb-1 text-2xl font-extrabold">{title}</h1>
      <p className="mb-6 text-sm text-slate-500">{footer.text} <Link className="font-semibold text-indigo-600" to={footer.to}>{footer.link}</Link></p>
      <Alert>{error}</Alert>
      <form onSubmit={handle} className="space-y-4">
        {fields.map((f) => (
          <label key={f.name} className="block text-sm font-medium">{f.label}
            <input className="input mt-1" required type={f.type || "text"} autoComplete={f.autoComplete}
                   minLength={f.minLength} value={values[f.name] || ""}
                   onChange={(e) => setValues({ ...values, [f.name]: e.target.value })} />
          </label>
        ))}
        <button className="btn btn-primary w-full" disabled={busy}>{busy ? "Please wait..." : submitLabel}</button>
      </form>
    </div>
  );
}
