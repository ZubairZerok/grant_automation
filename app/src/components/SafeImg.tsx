"use client";
/* eslint-disable @next/next/no-img-element -- remote logos/photos from many hosts; next/image would need every domain whitelisted */
import { useState, type CSSProperties } from "react";

/** <img> that degrades to a monogram tile when the remote logo/photo 404s or is missing. */
export default function SafeImg({ src, alt, style, title }: { src?: string | null; alt: string; style?: CSSProperties; title?: string }) {
  const [failedSrc, setFailedSrc] = useState<string | null>(null);
  if (!src || failedSrc === src) {
    const initials = alt.replace(/[^A-Za-z\s-]/g, " ").split(/[\s-]+/).filter((w) => w.length > 2 || /^[A-Z]/.test(w))
      .slice(0, 3).map((w) => w[0]).join("").toUpperCase() || "?";
    return (
      <div role="img" aria-label={alt} title={title} style={{
        ...style, display: "flex", alignItems: "center", justifyContent: "center", objectFit: undefined,
        background: "linear-gradient(135deg, #10b981, #047857)", color: "#fff", fontWeight: 800,
        fontSize: `calc(${typeof style?.width === "number" ? `${style.width}px` : "40px"} * 0.32)`, letterSpacing: "0.02em",
      }}>{initials}</div>
    );
  }
  return <img src={src} alt={alt} title={title} style={style} loading="lazy" onError={() => setFailedSrc(src)} />;
}
