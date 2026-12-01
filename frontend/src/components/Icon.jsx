import { icons, Leaf } from "lucide-react";

/** Affiche une icône Lucide à partir de son nom (stocké en base). */
export default function Icon({ name, size = 24, ...props }) {
  const Cmp = icons[name] || Leaf;
  return <Cmp size={size} strokeWidth={2.2} {...props} />;
}
