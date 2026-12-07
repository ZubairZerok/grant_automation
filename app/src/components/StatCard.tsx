"use client";
import { motion } from "framer-motion";

interface StatCardProps {
  value: number | string;
  label: string;
  icon: React.ReactNode;
  delay?: number;
  format?: "number" | "compact";
  onClick?: () => void;
}

function formatNum(n: number | string, fmt: "number" | "compact" = "compact"): string {
  const num = typeof n === "string" ? parseFloat(n) : n;
  if (isNaN(num)) return String(n);
  if (fmt === "compact") {
    if (num >= 1_000_000) return (num / 1_000_000).toFixed(1) + "M";
    if (num >= 10_000) return (num / 1_000).toFixed(1) + "K";
  }
  return num.toLocaleString();
}

export default function StatCard({ value, label, icon, delay = 0, format = "compact", onClick }: StatCardProps) {
  return (
    <motion.div
      className="stat-card glass"
      initial={{ opacity: 0, y: 20 }}
      animate={{ opacity: 1, y: 0 }}
      transition={{ duration: 0.4, delay, ease: [0.16, 1, 0.3, 1] }}
      onClick={onClick}
      style={{ cursor: onClick ? "pointer" : "default" }}
      whileHover={onClick ? { y: -3 } : {}}
    >
      <div className="stat-icon">{icon}</div>
      <div className="stat-value count-up">{formatNum(value, format)}</div>
      <div className="stat-label">{label}</div>
    </motion.div>
  );
}
