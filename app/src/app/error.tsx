"use client";

import React, { useEffect } from "react";
import { AlertTriangle, RefreshCw, Home } from "lucide-react";
import Link from "next/link";

export default function ErrorBoundary({
  error,
  reset,
}: {
  error: Error & { digest?: string };
  reset: () => void;
}) {
  useEffect(() => {
    console.error("ScholarInsyt Route Error:", error);
  }, [error]);

  return (
    <div
      style={{
        minHeight: "70vh",
        display: "flex",
        alignItems: "center",
        justifyContent: "center",
        padding: "2rem",
      }}
    >
      <div
        className="glass"
        style={{
          maxWidth: "520px",
          width: "100%",
          padding: "2.5rem",
          borderRadius: "16px",
          textAlign: "center",
          border: "1px solid rgba(239, 68, 68, 0.2)",
          boxShadow: "0 20px 40px rgba(0, 0, 0, 0.08)",
        }}
      >
        <div
          style={{
            width: "56px",
            height: "56px",
            borderRadius: "50%",
            backgroundColor: "rgba(239, 68, 68, 0.1)",
            display: "flex",
            alignItems: "center",
            justifyContent: "center",
            margin: "0 auto 1.5rem auto",
            color: "#ef4444",
          }}
        >
          <AlertTriangle size={28} />
        </div>

        <h2
          style={{
            fontSize: "1.4rem",
            fontWeight: 800,
            color: "var(--ink)",
            marginBottom: "0.75rem",
          }}
        >
          Unable to Load Academic Intelligence
        </h2>

        <p
          style={{
            fontSize: "0.9rem",
            color: "var(--slate)",
            lineHeight: 1.6,
            marginBottom: "1.5rem",
          }}
        >
          {error?.message ||
            "The system encountered an unexpected issue while fetching research data. Please retry or check the backend status."}
        </p>

        <div
          style={{
            display: "flex",
            alignItems: "center",
            justifyContent: "center",
            gap: "1rem",
            flexWrap: "wrap",
          }}
        >
          <button
            onClick={() => reset()}
            className="btn btn-green"
            style={{
              display: "inline-flex",
              alignItems: "center",
              gap: "8px",
              padding: "10px 20px",
              fontWeight: 600,
            }}
          >
            <RefreshCw size={16} />
            Try Again
          </button>

          <Link
            href="/"
            className="btn btn-outline"
            style={{
              display: "inline-flex",
              alignItems: "center",
              gap: "8px",
              padding: "10px 20px",
              fontWeight: 600,
              textDecoration: "none",
            }}
          >
            <Home size={16} />
            Dashboard
          </Link>
        </div>
      </div>
    </div>
  );
}
