import { useEffect, useState } from "react";
import { Lock } from "lucide-react";
import { api } from "../api";
import Icon from "../components/Icon";

export default function Badges() {
  const [badges, setBadges] = useState([]);

  useEffect(() => {
    api("/badges/").then(setBadges).catch(() => {});
  }, []);

  const unlocked = badges.filter((b) => b.unlocked).length;

  return (
    <div className="page">
      <header className="page-header">
        <h1>Mes badges</h1>
        <p>
          <strong>{unlocked}</strong> sur {badges.length} débloqués
        </p>
      </header>

      <div className="badge-grid">
        {badges.map((b) => (
          <div key={b.id} className={`badge-card ${b.unlocked ? "unlocked" : "locked"}`} style={{ "--c": b.color }}>
            <div className="badge-medal">
              <Icon name={b.icon} size={30} color="#fff" />
              {!b.unlocked && (
                <span className="badge-lock">
                  <Lock size={12} />
                </span>
              )}
            </div>
            <strong>{b.name}</strong>
            <small>{b.description}</small>
            {!b.unlocked && (
              <div className="mini-bar">
                <div style={{ width: `${b.progress}%` }} />
              </div>
            )}
          </div>
        ))}
      </div>
    </div>
  );
}
