import Icon from "./Icon";

const COLORS = ["#22c55e", "#06b6d4", "#f59e0b", "#ec4899", "#8b5cf6", "#84cc16"];

/** Fenêtre de fête : montée de niveau et/ou nouveaux badges. */
export default function Celebration({ levelUp, badges = [], onClose }) {
  const confetti = Array.from({ length: 36 }, (_, i) => (
    <i
      key={i}
      className="confetti"
      style={{
        left: `${Math.random() * 100}%`,
        background: COLORS[i % COLORS.length],
        animationDelay: `${Math.random() * 0.6}s`,
        animationDuration: `${1.8 + Math.random() * 1.4}s`,
        transform: `rotate(${Math.random() * 360}deg)`,
      }}
    />
  ));

  return (
    <div className="overlay" onClick={onClose}>
      {confetti}
      <div className="celebration pop-in" onClick={(e) => e.stopPropagation()}>
        {levelUp && (
          <>
            <div className="celebration-icon" style={{ background: "linear-gradient(135deg,#34d399,#059669)" }}>
              <Icon name={levelUp.icon} size={48} color="#fff" />
            </div>
            <h2>Niveau {levelUp.number} !</h2>
            <p>Tu es maintenant <strong>{levelUp.name}</strong>. La planète te dit merci 🌍</p>
          </>
        )}
        {badges.map((b) => (
          <div key={b.name} className="celebration-badge">
            <span className="badge-dot" style={{ background: b.color }}>
              <Icon name={b.icon} size={24} color="#fff" />
            </span>
            <div>
              <small>Nouveau badge</small>
              <strong>{b.name}</strong>
            </div>
          </div>
        ))}
        <button className="btn-primary" onClick={onClose}>
          Trop bien !
        </button>
      </div>
    </div>
  );
}
