import { useEffect, useState } from "react";
import { Crown } from "lucide-react";
import { api } from "../api";
import Icon from "../components/Icon";

export default function Leaderboard() {
  const [rows, setRows] = useState([]);

  useEffect(() => {
    api("/leaderboard/").then(setRows).catch(() => {});
  }, []);

  const podium = [rows[1], rows[0], rows[2]].filter(Boolean);
  const rest = rows.slice(3);

  return (
    <div className="page">
      <header className="page-header">
        <h1>Classement</h1>
        <p>Les héros et héroïnes de la planète</p>
      </header>

      <div className="podium">
        {podium.map((u) => (
          <div key={u.username} className={`podium-step rank-${u.rank} ${u.is_me ? "me" : ""}`}>
            {u.rank === 1 && <Crown className="crown" size={28} color="#f59e0b" fill="#fde68a" />}
            <span className="avatar" style={{ background: u.avatar_color }}>
              <Icon name={u.avatar_icon} size={u.rank === 1 ? 30 : 24} color="#fff" />
            </span>
            <strong>{u.name}</strong>
            <small>{u.points} pts</small>
            <div className="step">{u.rank}</div>
          </div>
        ))}
      </div>

      <ul className="rank-list">
        {rest.map((u) => (
          <li key={u.username} className={u.is_me ? "me" : ""}>
            <span className="rank-num">{u.rank}</span>
            <span className="avatar sm" style={{ background: u.avatar_color }}>
              <Icon name={u.avatar_icon} size={18} color="#fff" />
            </span>
            <span className="rank-name">
              {u.name}
              <small>{u.level}</small>
            </span>
            <strong>{u.points}</strong>
          </li>
        ))}
      </ul>
    </div>
  );
}
