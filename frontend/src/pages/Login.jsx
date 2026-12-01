import { useState } from "react";
import { Bike, Droplets, Leaf, LoaderCircle, Recycle, Sun, TreePine } from "lucide-react";
import { api } from "../api";

const FLOATING = [
  { Icon: Leaf, c: "#22c55e", x: "8%", y: "12%", d: "0s" },
  { Icon: Recycle, c: "#10b981", x: "78%", y: "8%", d: "1s" },
  { Icon: Bike, c: "#06b6d4", x: "84%", y: "32%", d: "2s" },
  { Icon: Droplets, c: "#3b82f6", x: "4%", y: "38%", d: "1.5s" },
  { Icon: Sun, c: "#f59e0b", x: "60%", y: "2%", d: "0.5s" },
  { Icon: TreePine, c: "#059669", x: "26%", y: "2%", d: "2.5s" },
];

export default function Login({ onLogin }) {
  const [mode, setMode] = useState("login");
  const [form, setForm] = useState({ username: "", password: "", first_name: "" });
  const [error, setError] = useState("");
  const [loading, setLoading] = useState(false);

  const update = (k) => (e) => setForm({ ...form, [k]: e.target.value });

  const submit = async (e) => {
    e.preventDefault();
    setError("");
    setLoading(true);
    try {
      const path = mode === "login" ? "/auth/login/" : "/auth/register/";
      const { token } = await api(path, { method: "POST", body: form });
      onLogin(token);
    } catch (err) {
      setError(mode === "login" ? "Identifiant ou mot de passe incorrect" : err.message);
    } finally {
      setLoading(false);
    }
  };

  return (
    <div className="login">
      <div className="login-hero">
        {FLOATING.map(({ Icon, c, x, y, d }, i) => (
          <span key={i} className="float-bubble" style={{ left: x, top: y, background: c, animationDelay: d }}>
            <Icon size={22} color="#fff" />
          </span>
        ))}
        <div className="logo-button">
          <Leaf size={54} color="#fff" strokeWidth={2.4} />
        </div>
        <h1>
          Oh les beaux <span>boutons</span>
        </h1>
        <p>Un appui, un geste pour la planète.</p>
      </div>

      <form className="card login-card" onSubmit={submit}>
        <div className="segmented">
          <button type="button" className={mode === "login" ? "active" : ""} onClick={() => setMode("login")}>
            Connexion
          </button>
          <button type="button" className={mode === "register" ? "active" : ""} onClick={() => setMode("register")}>
            Inscription
          </button>
        </div>

        {mode === "register" && (
          <label className="field">
            <span>Prénom</span>
            <input value={form.first_name} onChange={update("first_name")} placeholder="Camille" />
          </label>
        )}
        <label className="field">
          <span>Identifiant</span>
          <input value={form.username} onChange={update("username")} autoComplete="username" required />
        </label>
        <label className="field">
          <span>Mot de passe</span>
          <input
            type="password"
            value={form.password}
            onChange={update("password")}
            autoComplete={mode === "login" ? "current-password" : "new-password"}
            required
          />
        </label>

        {error && <div className="form-error">{error}</div>}

        <button className="btn-primary" disabled={loading}>
          {loading ? <LoaderCircle className="spin" size={20} /> : mode === "login" ? "C'est parti !" : "Je m'inscris"}
        </button>
        {mode === "login" && (
          <p className="hint">
            Compte de démo : <strong>demo</strong> / <strong>demo1234</strong>
          </p>
        )}
      </form>
    </div>
  );
}
