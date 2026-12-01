import { useEffect, useState } from "react";
import { Check, LogOut } from "lucide-react";
import { api } from "../api";
import { useApp } from "../context";
import Icon from "../components/Icon";

const AVATARS = ["Sprout", "Leaf", "Flower2", "TreePine", "Sun", "Bike", "Bird", "Fish", "Rabbit", "Waves", "Mountain", "Snowflake"];
const COLORS = ["#22c55e", "#10b981", "#06b6d4", "#3b82f6", "#8b5cf6", "#ec4899", "#f97316", "#f59e0b"];

export default function Profile() {
  const { profile, refreshProfile, showToast, logout } = useApp();
  const [form, setForm] = useState(null);

  useEffect(() => {
    if (profile) {
      setForm({ first_name: profile.first_name, avatar_icon: profile.avatar_icon, avatar_color: profile.avatar_color });
    }
  }, [profile]);

  if (!profile || !form) return null;

  const save = async () => {
    try {
      await api("/me/", { method: "PATCH", body: form });
      await refreshProfile();
      showToast("Profil enregistré");
    } catch (e) {
      showToast(e.message, "info");
    }
  };

  return (
    <div className="page">
      <div className="profile-hero" style={{ "--c": form.avatar_color }}>
        <span className="avatar xl" style={{ background: form.avatar_color }}>
          <Icon name={form.avatar_icon} size={48} color="#fff" />
        </span>
        <h1>{form.first_name || profile.username}</h1>
        <p>
          <Icon name={profile.level.icon} size={16} /> {profile.level.name} · {profile.points} pts
        </p>
      </div>

      <section className="card">
        <label className="field">
          <span>Prénom</span>
          <input value={form.first_name} onChange={(e) => setForm({ ...form, first_name: e.target.value })} />
        </label>

        <div className="field">
          <span>Mon avatar</span>
          <div className="picker">
            {AVATARS.map((a) => (
              <button
                key={a}
                className={`pick ${form.avatar_icon === a ? "active" : ""}`}
                onClick={() => setForm({ ...form, avatar_icon: a })}
                style={{ "--c": form.avatar_color }}
              >
                <Icon name={a} size={22} />
              </button>
            ))}
          </div>
        </div>

        <div className="field">
          <span>Ma couleur</span>
          <div className="picker colors">
            {COLORS.map((c) => (
              <button
                key={c}
                className="swatch"
                style={{ background: c }}
                onClick={() => setForm({ ...form, avatar_color: c })}
                aria-label={c}
              >
                {form.avatar_color === c && <Check size={16} color="#fff" strokeWidth={3} />}
              </button>
            ))}
          </div>
        </div>

        <button className="btn-primary" onClick={save}>Enregistrer</button>
      </section>

      <section className="stats-list card">
        <div><span>Actions réalisées</span><strong>{profile.actions_count}</strong></div>
        <div><span>Série en cours</span><strong>{profile.streak} j</strong></div>
        <div><span>CO₂ évité</span><strong>{profile.co2_saved.toLocaleString("fr-FR", { maximumFractionDigits: 1 })} kg</strong></div>
      </section>

      <button className="btn-ghost" onClick={logout}>
        <LogOut size={18} /> Se déconnecter
      </button>
    </div>
  );
}
