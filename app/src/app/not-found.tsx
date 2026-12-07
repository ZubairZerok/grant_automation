import Link from "next/link";

export default function NotFound() {
  return (
    <div style={{
      display: "flex",
      flexDirection: "column",
      alignItems: "center",
      justifyContent: "center",
      minHeight: "70vh",
      textAlign: "center",
      padding: "2rem"
    }}>
      <h1 style={{ fontSize: "6rem", color: "#10b981", margin: 0, lineHeight: 1 }}>404</h1>
      <h2 style={{ margin: "1rem 0", fontSize: "2rem" }}>Page Not Found</h2>
      <p style={{ color: "#64748b", maxWidth: "450px", marginBottom: "2rem" }}>
        The page you are looking for does not exist or has been moved to another path.
      </p>
      <Link
        href="/"
        style={{
          background: "#10b981",
          color: "#ffffff",
          textDecoration: "none",
          borderRadius: "8px",
          padding: "0.75rem 1.5rem",
          fontWeight: "bold",
          display: "inline-block"
        }}
      >
        Go Home
      </Link>
    </div>
  );
}
