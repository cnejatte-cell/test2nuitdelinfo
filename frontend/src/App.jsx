import { useCallback, useEffect, useState } from "react";
import { Navigate, Route, Routes } from "react-router-dom";
import { api, getToken, setToken } from "./api";
import { AppContext } from "./context";
import BottomNav from "./components/BottomNav";
import Celebration from "./components/Celebration";
import Toast from "./components/Toast";
import Home from "./pages/Home";
import Activities from "./pages/Activities";
import Badges from "./pages/Badges";
import Leaderboard from "./pages/Leaderboard";
import Profile from "./pages/Profile";
import Login from "./pages/Login";

export default function App() {
  const [token, setTok] = useState(getToken());
  const [profile, setProfile] = useState(null);
  const [toast, setToast] = useState(null);
  const [celebration, setCelebration] = useState(null);

  const refreshProfile = useCallback(async () => {
    try {
      setProfile(await api("/me/"));
    } catch {
      /* géré par l'événement logout */
    }
  }, []);

  const login = (t) => {
    setToken(t);
    setTok(t);
  };

  const logout = useCallback(() => {
    setToken(null);
    setTok(null);
    setProfile(null);
  }, []);

  useEffect(() => {
    window.addEventListener("logout", logout);
    return () => window.removeEventListener("logout", logout);
  }, [logout]);

  useEffect(() => {
    if (token) refreshProfile();
  }, [token, refreshProfile]);

  const showToast = (message, tone = "success") => {
    setToast({ message, tone, id: Date.now() });
  };

  /** Appelé après un clic réussi sur un beau bouton. */
  const onCompleted = (result) => {
    setProfile(result.profile);
    const co2 = result.co2_saved ? ` · ${result.co2_saved.toLocaleString("fr-FR")} kg CO₂ évités` : "";
    showToast(`+${result.points_earned} points${co2}`);
    if (result.level_up || result.new_badges.length) {
      setCelebration({ levelUp: result.level_up ? result.profile.level : null, badges: result.new_badges });
    }
  };

  if (!token) return <Login onLogin={login} />;

  return (
    <AppContext.Provider value={{ profile, refreshProfile, onCompleted, showToast, logout }}>
      <div className="app">
        <main className="screen">
          <Routes>
            <Route path="/" element={<Home />} />
            <Route path="/boutons" element={<Activities />} />
            <Route path="/badges" element={<Badges />} />
            <Route path="/classement" element={<Leaderboard />} />
            <Route path="/profil" element={<Profile />} />
            <Route path="*" element={<Navigate to="/" />} />
          </Routes>
        </main>
        <BottomNav />
        {toast && <Toast key={toast.id} {...toast} onDone={() => setToast(null)} />}
        {celebration && <Celebration {...celebration} onClose={() => setCelebration(null)} />}
      </div>
    </AppContext.Provider>
  );
}
