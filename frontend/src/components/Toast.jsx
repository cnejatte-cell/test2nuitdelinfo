import { useEffect } from "react";
import { CircleAlert, Sparkles } from "lucide-react";

export default function Toast({ message, tone, onDone }) {
  useEffect(() => {
    const t = setTimeout(onDone, 2600);
    return () => clearTimeout(t);
    // eslint-disable-next-line react-hooks/exhaustive-deps
  }, []);

  return (
    <div className={`toast toast-${tone}`} role="status">
      {tone === "success" ? <Sparkles size={20} /> : <CircleAlert size={20} />}
      <span>{message}</span>
    </div>
  );
}
