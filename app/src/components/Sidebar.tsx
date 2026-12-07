"use client";
import { useState, useEffect, useRef } from "react";
import Link from "next/link";
import { usePathname } from "next/navigation";
import { motion, AnimatePresence } from "framer-motion";
import {
  LayoutDashboard, Search, BookOpen, Users, TrendingUp,
  Lightbulb, DollarSign, AlertCircle, Activity, HeartPulse,
  ChevronRight, ChevronLeft, Menu, X, Globe, FileText, Share2, Printer, Library,
  Table, FolderKanban, Compass, Brain, Bot, type LucideIcon
} from "lucide-react";

type NavItem = { icon: LucideIcon; label: string; path: string; badge?: string };

const navSections: { label: string; items: NavItem[] }[] = [
  {
    label: "National Brain & OS",
    items: [
      { icon: LayoutDashboard, label: "Dashboard", path: "/" },
      { icon: Brain, label: "Brain Terminal", path: "/brain" },
      { icon: Compass, label: "Discover Engine", path: "/discover" },
      { icon: FolderKanban, label: "Projects", path: "/projects" },
      { icon: Table, label: "Evidence Matrix", path: "/matrix" },
      { icon: Library, label: "Lit Review", path: "/lit-review" },
      { icon: FileText, label: "Paper Intel", path: "/papers" },
    ],
  },
  {
    label: "Innovation & Ventures",
    items: [
      { icon: Bot, label: "AgroTech Lab", path: "/agrotech", badge: "New" },
      { icon: Lightbulb, label: "Business Intel", path: "/business" },
      { icon: DollarSign, label: "Funding", path: "/funding" },
      { icon: Printer, label: "Reports", path: "/reports" },
    ],
  },
  {
    label: "Explore & Analytics",
    items: [
      { icon: Search, label: "Deep Search", path: "/search" },
      { icon: BookOpen, label: "Topics", path: "/topics" },
      { icon: Users, label: "Scholars", path: "/scholars" },
      { icon: Globe, label: "Institutions", path: "/institutions" },
      { icon: TrendingUp, label: "Trends", path: "/trends" },
      { icon: Activity, label: "Methods & Tools", path: "/methods" },
      { icon: AlertCircle, label: "Research Gaps", path: "/gaps" },
      { icon: Share2, label: "Knowledge Graph", path: "/graph" },
    ],
  },
  {
    label: "System",
    items: [{ icon: HeartPulse, label: "System Health", path: "/health" }],
  },
];

// Primary destinations for the 4-slot mobile tab bar.
const MOBILE_TABS = ["/", "/search", "/agrotech", "/brain"];

function isActive(pathname: string, path: string) {
  return pathname === path || (path !== "/" && pathname.startsWith(path + "/"));
}

// SVG Text-Based Vector Logo
function ScholarInsytLogo({ collapsed }: { collapsed: boolean }) {
  return (
    <div style={{ display: "flex", alignItems: "center", gap: 10 }}>
      {/* Monogram mark */}
      <div style={{
        width: 40,
        height: 40,
        borderRadius: 12,
        background: "linear-gradient(135deg, #10B981 0%, #059669 50%, #047857 100%)",
        display: "flex",
        alignItems: "center",
        justifyContent: "center",
        flexShrink: 0,
        boxShadow: "0 0 16px rgba(16,185,129,0.35), 0 2px 8px rgba(0,0,0,0.1)",
        position: "relative",
        overflow: "hidden",
      }}>
        {/* Subtle sheen */}
        <div style={{
          position: "absolute",
          top: 0, left: 0, right: 0,
          height: "50%",
          background: "rgba(255,255,255,0.15)",
          borderRadius: "12px 12px 0 0"
        }} />
        {/* "S" monogram */}
        <svg width="22" height="22" viewBox="0 0 22 22" fill="none" xmlns="http://www.w3.org/2000/svg">
          <path
            d="M16 6.5C16 4.8 14.5 3.5 11.5 3.5C8.5 3.5 6 5 6 7.5C6 9.5 7.5 10.5 10 11L12 11.5C14.5 12 16 13 16 15C16 17.5 13.5 19 10.5 19C7.5 19 5.5 17.5 5.5 15.5"
            stroke="white"
            strokeWidth="2.2"
            strokeLinecap="round"
          />
        </svg>
      </div>

      {/* Text mark — hidden when collapsed */}
      {!collapsed && (
        <div>
          <div style={{
            fontWeight: 800,
            fontSize: "1.05rem",
            lineHeight: 1.1,
            letterSpacing: "-0.03em",
            background: "linear-gradient(135deg, #059669, #047857)",
            WebkitBackgroundClip: "text",
            WebkitTextFillColor: "transparent",
            backgroundClip: "text",
            fontFamily: "var(--font-outfit), sans-serif"
          }}>
            Scholar<span style={{
              background: "linear-gradient(135deg, #10B981, #059669)",
              WebkitBackgroundClip: "text",
              WebkitTextFillColor: "transparent",
              backgroundClip: "text",
            }}>Insyt</span>
          </div>
          <div style={{
            fontSize: "0.6rem",
            color: "var(--slate)",
            letterSpacing: "0.1em",
            textTransform: "uppercase",
            fontWeight: 600,
            marginTop: 1
          }}>
            Research Intelligence
          </div>
        </div>
      )}
    </div>
  );
}

export default function Sidebar() {
  const pathname = usePathname() || "/";
  const [mobileMenuOpen, setMobileMenuOpen] = useState(false);
  const [isCollapsed, setIsCollapsed] = useState(false);
  const sidebarContentRef = useRef<HTMLDivElement>(null);

  // Restore the user's collapse preference after hydration (localStorage is client-only).
  useEffect(() => {
    if (window.localStorage.getItem("sidebar-collapsed") === "1") setIsCollapsed(true);
  }, []);

  useEffect(() => {
    document.documentElement.style.setProperty('--sidebar-width', isCollapsed ? '76px' : '240px');
    window.localStorage.setItem("sidebar-collapsed", isCollapsed ? "1" : "0");
  }, [isCollapsed]);

  const handleSidebarWheel = (e: React.WheelEvent<HTMLDivElement>) => {
    if (!sidebarContentRef.current) return;
    const content = sidebarContentRef.current;
    // If cursor is outside the scrollable content (e.g. over logo, header, footer), scroll content smoothly
    if (!content.contains(e.target as Node)) {
      content.scrollTop += e.deltaY;
    }
  };

  const filteredNavSections = navSections;

  const allNavItems = filteredNavSections.flatMap((s) => s.items);
  const mobileTabs = MOBILE_TABS.map((p) => allNavItems.find((i) => i.path === p)!).filter(Boolean);

  return (
    <>
      {/* Desktop sidebar */}
      <div className="sidebar" onWheel={handleSidebarWheel}>
        {/* Logo */}
        <div style={{ position: "relative", display: "flex", alignItems: "center", justifyContent: isCollapsed ? "center" : "space-between", padding: isCollapsed ? "0.25rem 0 0.75rem" : "0.25rem 0.5rem 0.75rem" }}>
          <ScholarInsytLogo collapsed={isCollapsed} />
          <button
            onClick={() => setIsCollapsed(!isCollapsed)}
            aria-label={isCollapsed ? "Expand sidebar navigation" : "Collapse sidebar navigation"}
            style={{ position: "absolute", top: 4, right: -12, background: "var(--surface)", border: "1px solid var(--glass-border)", borderRadius: "50%", width: 24, height: 24, display: "flex", alignItems: "center", justifyContent: "center", cursor: "pointer", boxShadow: "var(--shadow-sm)", zIndex: 60, color: "var(--green-mid)" }}
          >
            {isCollapsed ? <ChevronRight size={14} /> : <ChevronLeft size={14} />}
          </button>
        </div>

        <div className="divider" style={{ margin: "0 0 0.5rem" }} />

        <div className="sidebar-content" ref={sidebarContentRef}>
          {filteredNavSections.map((section) => (
            <div key={section.label}>
              {!isCollapsed && <div className="sidebar-section-label">{section.label}</div>}
              {section.items.map((item) => {
                const active = isActive(pathname, item.path);
                return (
                  <Link
                    key={item.path}
                    href={item.path}
                    className={`sidebar-link ${active ? "active" : ""}`}
                    aria-current={active ? "page" : undefined}
                    title={isCollapsed ? item.label : undefined}
                    style={isCollapsed ? { justifyContent: "center", padding: "0.6rem 0" } : undefined}
                  >
                    <div style={{ display: "flex", alignItems: "center", justifyContent: "center", width: 20, height: 20, flexShrink: 0, position: "relative" }}>
                      <item.icon size={isCollapsed ? 18 : 15} strokeWidth={active ? 2.5 : 1.8} />
                      {isCollapsed && item.badge && (
                        <span style={{ position: "absolute", top: -3, right: -4, width: 7, height: 7, borderRadius: "50%", background: "#7c3aed", boxShadow: "0 0 0 2px #fff" }} />
                      )}
                    </div>
                    {!isCollapsed && (
                      <>
                        <span style={{ overflow: "hidden", textOverflow: "ellipsis", whiteSpace: "nowrap" }}>{item.label}</span>
                        {item.badge && !active && <span className="nav-badge">{item.badge}</span>}
                        {active && (
                          <motion.span layoutId="sidebar-active" style={{ marginLeft: "auto", display: "flex" }} initial={false}>
                            <ChevronRight size={13} />
                          </motion.span>
                        )}
                      </>
                    )}
                  </Link>
                );
              })}
            </div>
          ))}
        </div>

        <div className="divider" />
        {!isCollapsed && (
          <div style={{ padding: "0.6rem 0.75rem", borderRadius: 10, background: "linear-gradient(135deg, rgba(16,185,129,0.08), rgba(5,150,105,0.05))", border: "1px solid rgba(16,185,129,0.15)", position: "relative" }}>
            <div style={{ display: "flex", alignItems: "center", gap: 6, marginBottom: 3 }}>
              <div style={{ width: 6, height: 6, borderRadius: "50%", background: "#10B981", boxShadow: "0 0 6px #10B981" }} />
              <span style={{ fontWeight: 700, fontSize: "0.78rem", color: "var(--green-dark)" }}>ScholarInsyt</span>
            </div>
            <div style={{ fontSize: "0.68rem", color: "var(--slate)", lineHeight: 1.4 }}>v1.0 · Bangladesh Agriculture Research</div>
          </div>
        )}
      </div>

      {/* Mobile bottom nav */}
      <nav className="mobile-nav" aria-label="Mobile Navigation">
        {mobileTabs.map((item) => {
          const active = isActive(pathname, item.path);
          return (
            <Link
              key={item.path}
              href={item.path}
              onClick={() => setMobileMenuOpen(false)}
              aria-current={active ? "page" : undefined}
              style={{
                display: "flex", flexDirection: "column",
                alignItems: "center", gap: 3,
                background: "none", border: "none",
                padding: "4px 8px", cursor: "pointer",
                color: active ? "var(--green-mid)" : "var(--slate)",
                fontSize: "0.6rem", fontWeight: active ? 700 : 500,
                textDecoration: "none",
              }}
            >
              <item.icon size={20} strokeWidth={active ? 2.5 : 1.8} />
              {item.label}
            </Link>
          );
        })}
        <button
          onClick={() => setMobileMenuOpen(!mobileMenuOpen)}
          aria-label={mobileMenuOpen ? "Close navigation menu" : "Open all navigation menu options"}
          style={{
            display: "flex", flexDirection: "column",
            alignItems: "center", gap: 3,
            background: "none", border: "none",
            padding: "4px 8px", cursor: "pointer",
            color: mobileMenuOpen ? "var(--green-mid)" : "var(--slate)",
            fontSize: "0.6rem", fontWeight: mobileMenuOpen ? 700 : 500,
          }}
        >
          {mobileMenuOpen ? <X size={20} /> : <Menu size={20} />}
          More
        </button>
      </nav>

      {/* Mobile full menu overlay */}
      <AnimatePresence>
        {mobileMenuOpen && (
          <>
            <motion.div
              initial={{ opacity: 0 }}
              animate={{ opacity: 1 }}
              exit={{ opacity: 0 }}
              transition={{ duration: 0.2 }}
              onClick={() => setMobileMenuOpen(false)}
              style={{
                position: "fixed", inset: 0,
                background: "rgba(15, 23, 42, 0.4)",
                zIndex: 80, backdropFilter: "blur(4px)"
              }}
            />
            <motion.div
              initial={{ opacity: 0, y: "100%" }}
              animate={{ opacity: 1, y: 0 }}
              exit={{ opacity: 0, y: "100%" }}
              transition={{ type: "spring" as const, damping: 25, stiffness: 200 }}
              style={{
                position: "fixed", bottom: "70px", left: 0, right: 0,
                background: "rgba(255, 255, 255, 0.98)", backdropFilter: "blur(16px)",
                borderTop: "1px solid var(--glass-border)",
                padding: "1.5rem", zIndex: 90, borderTopLeftRadius: 24, borderTopRightRadius: 24,
                boxShadow: "0 -8px 32px rgba(0,0,0,0.08)",
                maxHeight: "70vh", overflowY: "auto",
              }}
            >
              <div style={{ display: "grid", gridTemplateColumns: "repeat(auto-fit, minmax(130px, 1fr))", gap: "0.75rem" }}>
                {allNavItems.map((item) => {
                  const active = isActive(pathname, item.path);
                  return (
                    <Link
                      key={`menu-${item.path}`}
                      href={item.path}
                      onClick={() => setMobileMenuOpen(false)}
                      style={{
                        display: "flex", alignItems: "center", gap: 10,
                        padding: "1rem", borderRadius: 12,
                        background: active ? "var(--green-light)" : "var(--slate-light)",
                        color: active ? "var(--green-mid)" : "var(--ink)",
                        border: "1px solid",
                        borderColor: active ? "var(--green-glow)" : "transparent",
                        fontSize: "0.875rem", fontWeight: active ? 700 : 500,
                        textAlign: "left", cursor: "pointer", textDecoration: "none",
                      }}
                    >
                      <item.icon size={18} /> {item.label}
                    </Link>
                  );
                })}
              </div>
            </motion.div>
          </>
        )}
      </AnimatePresence>
    </>
  );
}
