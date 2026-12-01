import { useState } from "react";
import { Check, Cloud, LoaderCircle } from "lucide-react";
import { api } from "../api";
import { useApp } from "../context";
import Icon from "./Icon";

/**
 * Le « beau bouton » : un gros bouton rond et coloré.
 * Un appui = une action pour la planète.
 */
export default function BeauBouton({ activity, onChange, size = "md" }) {
  const { onCompleted, showToast } = useApp();
  const [state, setState] = useState(activity.done_today ? "done" : "idle");
  const [burst, setBurst] = useState(0);
  const color = activity.category.color;

  const press = async () => {
    if (state !== "idle") return;
    setState("loading");
    try {
      const result = await api(`/activities/${activity.id}/complete/`, { method: "POST" });
      setBurst((b) => b + 1);
      setState("done");
      onCompleted(result);
      onChange?.();
    } catch (e) {
      setState(e.message.includes("Déjà") ? "done" : "idle");
      showToast(e.message, "info");
    }
  };

  return (
    <div className={`beau-bouton ${size} ${state}`} style={{ "--c": color }}>
      <button
        className="bb-button"
        onClick={press}
        disabled={state !== "idle"}
        aria-label={activity.title}
      >
        <span className="bb-ring" />
        <span className="bb-face">
          {state === "loading" ? (
            <LoaderCircle className="spin" size={size === "lg" ? 44 : 32} color="#fff" />
          ) : (
            <Icon name={activity.icon} size={size === "lg" ? 48 : 34} color="#fff" />
          )}
        </span>
        {state === "done" && (
          <span className="bb-check">
            <Check size={16} strokeWidth={3.5} />
          </span>
        )}
        {burst > 0 && (
          <span key={burst} className="bb-burst">
            {Array.from({ length: 10 }).map((_, i) => (
              <i key={i} style={{ "--a": `${i * 36}deg` }} />
            ))}
            <b>+{activity.points}</b>
          </span>
        )}
      </button>
      <div className="bb-title">{activity.title}</div>
      <div className="bb-meta">
        <span className="chip" style={{ color }}>+{activity.points} pts</span>
        {activity.co2_saved > 0 && (
          <span className="chip chip-soft">
            <Cloud size={12} /> {activity.co2_saved.toLocaleString("fr-FR")} kg
          </span>
        )}
      </div>
    </div>
  );
}
