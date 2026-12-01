import { useEffect, useState } from "react";
import { Link } from "react-router-dom";
import { ChevronRight, Cloud, Flame, Globe, Star, Users, Zap } from "lucide-react";
import { api } from "../api";
import { useApp } from "../context";
import BeauBouton from "../components/BeauBouton";
import Icon from "../components/Icon";
import ProgressRing from "../components/ProgressRing";

const MESSAGES = [
  "Chaque petit geste compte !",
  "Ensemble, on fait pousser de belles choses.",
  "La planète adore tes boutons.",
  "Un clic de plus pour un air plus pur.",
];

export default function Home() {
  const { profile } = useApp();
  const [challenge, setChallenge] = useState(null);
  const [stats, setStats] = useState(null);
  const [history, setHistory] = useState([]);

  const load = () => {
    api("/daily-challenge/").then(setChallenge).catch(() => {});
    api("/stats/").then(setStats).catch(() => {});
    api("/completions/").then((d) => setHistory(d.slice(0, 5))).catch(() => {});
  };
  useEffect(load, []);

  if (!profile) return <div className="loading-screen"><span className="pulse-dot" /></div>;

  const name = profile.first_name || profile.username;
  const message = MESSAGES[new Date().getDate() % MESSAGES.length];

  return (
    <div className="page">
      <header className="hello">
        <div>
          <small>Bonjour {name} 👋</small>
          <h1>{message}</h1>
        </div>
        <Link to="/profil" className="avatar" style={{ background: profile.avatar_color }}>
          <Icon name={profile.avatar_icon} size={26} color="#fff" />
        </Link>
      </header>

      <section className="level-card">
        <ProgressRing value={profile.level.progress} size={96}>
          <Icon name={profile.level.icon} size={36} color="#fff" />
        </ProgressRing>
        <div className="level-text">
          <small>Niveau {profile.level.number}</small>
          <h2>{profile.level.name}</h2>
          {profile.level.next_name ? (
            <p>
              Encore <strong>{profile.level.next_at - profile.points} pts</strong> pour devenir {profile.level.next_name}
            </p>
          ) : (
            <p>Niveau maximum atteint, bravo !</p>
          )}
        </div>
      </section>

      <section className="stats-row">
        <Stat icon={Star} color="#f59e0b" value={profile.points} label="points" />
        <Stat icon={Flame} color="#f97316" value={profile.streak} label={profile.streak > 1 ? "jours" : "jour"} />
        <Stat icon={Cloud} color="#06b6d4" value={profile.co2_saved.toLocaleString("fr-FR", { maximumFractionDigits: 1 })} label="kg CO₂" />
      </section>

      {challenge && (
        <section className="card challenge">
          <div className="section-title">
            <Zap size={18} color="#f59e0b" fill="#fde68a" />
            <span>Défi du jour</span>
            <em className="x2">bonus planète</em>
          </div>
          <div className="challenge-body">
            <BeauBouton activity={challenge} size="lg" onChange={load} />
            <p className="tip">{challenge.tip}</p>
          </div>
        </section>
      )}

      <Link to="/boutons" className="cta-card">
        <span className="cta-icons">
          {["Bike", "Recycle", "Lightbulb", "Salad"].map((n, i) => (
            <span key={n} style={{ "--i": i }}><Icon name={n} size={18} color="#fff" /></span>
          ))}
        </span>
        <span>
          <strong>Tous les beaux boutons</strong>
          <small>{profile.today_count} action{profile.today_count > 1 ? "s" : ""} aujourd'hui</small>
        </span>
        <ChevronRight />
      </Link>

      {stats && (
        <section className="community">
          <div className="section-title">
            <Globe size={18} color="#10b981" />
            <span>La communauté</span>
          </div>
          <div className="community-grid">
            <div><Users size={20} /><strong>{stats.members}</strong><small>membres</small></div>
            <div><Zap size={20} /><strong>{stats.actions}</strong><small>actions</small></div>
            <div><Cloud size={20} /><strong>{Math.round(stats.co2_saved)}</strong><small>kg CO₂ évités</small></div>
          </div>
        </section>
      )}

      {history.length > 0 && (
        <section>
          <div className="section-title"><span>Mes dernières actions</span></div>
          <ul className="history">
            {history.map((h) => (
              <li key={h.id}>
                <span className="history-icon" style={{ background: h.activity.color }}>
                  <Icon name={h.activity.icon} size={18} color="#fff" />
                </span>
                <span className="history-title">{h.activity.title}</span>
                <span className="history-pts">+{h.points}</span>
              </li>
            ))}
          </ul>
        </section>
      )}
    </div>
  );
}

function Stat({ icon: I, color, value, label }) {
  return (
    <div className="stat">
      <span className="stat-icon" style={{ background: `${color}22`, color }}>
        <I size={20} strokeWidth={2.5} />
      </span>
      <strong>{value}</strong>
      <small>{label}</small>
    </div>
  );
}
