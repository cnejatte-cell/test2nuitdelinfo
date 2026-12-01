import { useEffect, useState } from "react";
import { LayoutGrid } from "lucide-react";
import { api } from "../api";
import BeauBouton from "../components/BeauBouton";
import Icon from "../components/Icon";

export default function Activities() {
  const [categories, setCategories] = useState([]);
  const [activities, setActivities] = useState(null);
  const [current, setCurrent] = useState("");

  useEffect(() => {
    api("/categories/").then(setCategories).catch(() => {});
  }, []);

  useEffect(() => {
    setActivities(null);
    api(`/activities/${current ? `?category=${current}` : ""}`).then(setActivities).catch(() => setActivities([]));
  }, [current]);

  const done = activities?.filter((a) => a.done_today).length ?? 0;

  return (
    <div className="page">
      <header className="page-header">
        <h1>Les beaux boutons</h1>
        <p>Appuie dès que tu fais un geste pour la planète.</p>
      </header>

      <div className="chips-scroll">
        <button className={`cat-chip ${current === "" ? "active" : ""}`} onClick={() => setCurrent("")} style={{ "--c": "#10b981" }}>
          <LayoutGrid size={16} /> Tous
        </button>
        {categories.map((c) => (
          <button
            key={c.slug}
            className={`cat-chip ${current === c.slug ? "active" : ""}`}
            onClick={() => setCurrent(c.slug)}
            style={{ "--c": c.color }}
          >
            <Icon name={c.icon} size={16} /> {c.name}
          </button>
        ))}
      </div>

      {activities && (
        <div className="today-bar">
          <div className="today-fill" style={{ width: `${activities.length ? (done * 100) / activities.length : 0}%` }} />
          <span>
            {done} / {activities.length} faits aujourd'hui
          </span>
        </div>
      )}

      <div className="button-grid">
        {activities === null
          ? Array.from({ length: 6 }).map((_, i) => <div key={i} className="skeleton" />)
          : activities.map((a) => <BeauBouton key={a.id} activity={a} />)}
      </div>
    </div>
  );
}
