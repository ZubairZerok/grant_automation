import React from "react";
import { Activity } from "lucide-react";

export default function Loading() {
  return (
    <div
      style={{
        minHeight: "60vh",
        display: "flex",
        flexDirection: "column",
        alignItems: "center",
        justifyContent: "center",
        gap: "1rem",
        color: "var(--slate)",
      }}
    >
      <Activity size={36} color="var(--green-mid)" className="animate-spin" />
      <span style={{ fontSize: "0.95rem", fontWeight: 600 }}>Loading ScholarInsyt Intelligence...</span>
    </div>
  );
}
