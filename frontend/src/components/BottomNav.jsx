import { NavLink } from "react-router-dom";
import { Award, House, LayoutGrid, Trophy, User } from "lucide-react";

const TABS = [
  { to: "/", label: "Accueil", Icon: House },
  { to: "/boutons", label: "Boutons", Icon: LayoutGrid },
  { to: "/badges", label: "Badges", Icon: Award },
  { to: "/classement", label: "Classement", Icon: Trophy },
  { to: "/profil", label: "Profil", Icon: User },
];

export default function BottomNav() {
  return (
    <nav className="bottom-nav">
      {TABS.map(({ to, label, Icon }) => (
        <NavLink key={to} to={to} end={to === "/"} className="nav-item">
          <span className="nav-icon">
            <Icon size={22} strokeWidth={2.4} />
          </span>
          <span className="nav-label">{label}</span>
        </NavLink>
      ))}
    </nav>
  );
}
