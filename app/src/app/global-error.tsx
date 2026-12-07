"use client";

import { useEffect } from "react";

export default function GlobalError({
  error,
  reset,
}: {
  error: Error & { digest?: string };
  reset: () => void;
}) {
  useEffect(() => {
    console.error(error);
  }, [error]);

  return (
    <html lang="en">
      <body style={{
        background: "#f8fafc",
        color: "#0f172a",
        fontFamily: "sans-serif",
        display: "flex",
        flexDirection: "column",
        alignItems: "center",
        justifyContent: "center",
        height: "100vh",
        margin: 0,
        padding: "2rem",
        textAlign: "center"
      }}>
        <div style={{
          background: "#ffffff",
          border: "1px solid rgba(15, 23, 42, 0.08)",
          borderRadius: "16px",
          padding: "3rem",
          maxWidth: "500px",
          boxShadow: "0 8px 32px rgba(0,0,0,0.05)"
        }}>
          <h2 style={{ color: "#ef4444", marginBottom: "1rem" }}>Critical Application Error</h2>
          <p style={{ color: "#475569", marginBottom: "2rem", lineHeight: "1.6" }}>
            A critical error occurred in the application root layout.
          </p>
          <button
            onClick={() => reset()}
            style={{
              background: "#10b981",
              color: "#ffffff",
              border: "none",
              borderRadius: "8px",
              padding: "0.75rem 1.5rem",
              fontWeight: "bold",
              cursor: "pointer",
              transition: "background 0.2s"
            }}
            onMouseOver={(e) => e.currentTarget.style.background = "#059669"}
            onMouseOut={(e) => e.currentTarget.style.background = "#10b981"}
          >
            Try again
          </button>
        </div>
      </body>
    </html>
  );
}
