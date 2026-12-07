"use client";

import { useState, useEffect, useMemo, useRef } from "react";
import { motion, AnimatePresence } from "framer-motion";
import { Database, CheckCircle, Clock, Activity, HardDrive, Users, Building2, RefreshCw } from "lucide-react";
import { api } from "../../lib/api";

export default function HealthPage() {
  const [health, setHealth] = useState<any>(null);
  const [loading, setLoading] = useState(true);
  const [autoRefresh, setAutoRefresh] = useState(true);
  const [lastRefreshed, setLastRefreshed] = useState<Date | null>(null);

  const fetchHealth = () => {
    setLoading(true);
    api.health()
      .then(res => {
        setHealth(res);
        setLastRefreshed(new Date());
      })
      .catch(console.error)
      .finally(() => setLoading(false));
  };

  useEffect(() => {
    fetchHealth();
  }, []);

  useEffect(() => {
    let interval: NodeJS.Timeout;
    if (autoRefresh) {
      interval = setInterval(() => {
        fetchHealth();
      }, 10000); // 10s poll
    }
    return () => clearInterval(interval);
  }, [autoRefresh]);

  const maxTableCount = useMemo(() => {
    if (!health?.table_stats || health.table_stats.length === 0) return 1;
    return Math.max(...health.table_stats.map((t: any) => t.count));
  }, [health]);

  const isOperational = health?.system_status === "Operational";

  const containerVariants = {
    hidden: { opacity: 0 },
    show: {
      opacity: 1,
      transition: { staggerChildren: 0.1 }
    }
  };

  const itemVariants = {
    hidden: { y: 20, opacity: 0 },
    show: { y: 0, opacity: 1, transition: { type: "spring" as const, stiffness: 100 } }
  };

  return (
    <motion.div className="fade-in" initial="hidden" animate="show" variants={containerVariants} style={{ display: "flex", flexDirection: "column", gap: "2rem" }}>
      <header style={{ display: "flex", justifyContent: "space-between", alignItems: "flex-end", flexWrap: "wrap", gap: "1rem" }}>
        <div>
          <h1 style={{ fontSize: "2.5rem", fontWeight: 800, color: "var(--ink)", marginBottom: "0.5rem", display: "flex", alignItems: "center", gap: "12px" }}>
            Database Health Hub
            {isOperational && (
              <span className="live-dot" style={{ display: "inline-block", width: "12px", height: "12px", borderRadius: "50%", background: "var(--green-mid)", boxShadow: "0 0 0 rgba(16, 185, 129, 0.4)", animation: "pulse 2s infinite" }} />
            )}
          </h1>
          <p style={{ color: "var(--slate)", fontSize: "1.1rem", display: "flex", alignItems: "center", gap: "8px" }}>
            Live monitoring <Activity size={16} />
            {lastRefreshed && (
              <span style={{ fontSize: "0.85rem", opacity: 0.7 }}>
                (Last updated: {lastRefreshed.toLocaleTimeString()})
              </span>
            )}
          </p>
        </div>
        <div style={{ display: "flex", alignItems: "center", gap: "12px", background: "var(--surface)", padding: "8px 16px", borderRadius: "var(--radius)", border: "1px solid var(--glass-border)" }}>
          <span style={{ fontSize: "0.9rem", fontWeight: 600, color: "var(--slate)" }}>Auto-Refresh (10s)</span>
          <label className="switch">
            <input type="checkbox" checked={autoRefresh} onChange={(e) => setAutoRefresh(e.target.checked)} />
            <span className="slider round"></span>
          </label>
          <button onClick={fetchHealth} className="btn btn-ghost" style={{ padding: "6px", marginLeft: "4px" }} disabled={loading}>
            <RefreshCw size={16} className={loading ? "animate-spin" : ""} color="var(--slate)" />
          </button>
        </div>
      </header>

      {/* Core Metrics (Grid-4) */}
      <motion.div className="grid-4" variants={containerVariants}>
        <motion.div className="stat-card" variants={itemVariants} style={{ borderTop: isOperational ? "4px solid var(--green-mid)" : "4px solid var(--danger)" }}>
          <div className="stat-icon" style={{ background: isOperational ? "var(--green-light)" : "rgba(239, 68, 68, 0.1)", color: isOperational ? "var(--green-mid)" : "var(--danger)" }}><CheckCircle size={20} /></div>
          <div className="stat-label">System Status</div>
          <div className="stat-value" style={{ fontSize: "1.5rem", color: isOperational ? "var(--green-dark)" : "var(--danger)" }}>
            {health?.system_status || "Checking..."}
          </div>
        </motion.div>

        <motion.div className="stat-card" variants={itemVariants}>
          <div className="stat-icon" style={{ background: "rgba(59, 130, 246, 0.1)", color: "#3b82f6" }}><HardDrive size={20} /></div>
          <div className="stat-label">Database Size</div>
          <div className="stat-value count-up">{health?.db_size_mb ? `${health.db_size_mb.toFixed(2)} MB` : "..."}</div>
        </motion.div>

        <motion.div className="stat-card" variants={itemVariants}>
          <div className="stat-icon" style={{ background: "rgba(217, 119, 6, 0.1)", color: "#d97706" }}><Database size={20} /></div>
          <div className="stat-label">Total Papers</div>
          <div className="stat-value count-up">{health?.total_papers?.toLocaleString() || "..."}</div>
        </motion.div>

        <motion.div className="stat-card" variants={itemVariants}>
          <div className="stat-icon" style={{ background: "rgba(219, 39, 119, 0.1)", color: "#db2777" }}><Building2 size={20} /></div>
          <div className="stat-label">Institutions</div>
          <div className="stat-value count-up">{health?.total_institutions?.toLocaleString() || "..."}</div>
        </motion.div>
      </motion.div>

      {/* Table Volumes (Progress Bars) */}
      <motion.div className="glass" style={{ padding: "2rem", display: "flex", flexDirection: "column", gap: "1.5rem" }} variants={itemVariants}>
        <div style={{ display: "flex", justifyContent: "space-between", alignItems: "center" }}>
          <h2 style={{ fontSize: "1.5rem", fontWeight: 800, color: "var(--ink)" }}>Table Volumes</h2>
          <span style={{ color: "var(--slate)", fontSize: "0.9rem", fontWeight: 600 }}>Row count distribution</span>
        </div>
        
        <div style={{ display: "flex", flexDirection: "column", gap: "1.25rem" }}>
          {!health?.table_stats ? (
            <div style={{ display: "flex", justifyContent: "center", padding: "2rem" }}><Activity size={24} className="animate-spin" color="var(--green-mid)" /></div>
          ) : (
            health.table_stats.map((table: any) => {
              const percentage = ((table.count / maxTableCount) * 100).toFixed(1);
              return (
                <div key={table.name} style={{ display: "flex", flexDirection: "column", gap: "8px" }}>
                  <div style={{ display: "flex", justifyContent: "space-between", alignItems: "center", fontSize: "0.95rem", fontWeight: 600 }}>
                    <span style={{ color: "var(--ink)" }}>{table.name}</span>
                    <span style={{ color: "var(--slate)" }}>{table.count.toLocaleString()} rows</span>
                  </div>
                  <div style={{ width: "100%", height: "12px", background: "var(--slate-light)", borderRadius: "99px", overflow: "hidden" }}>
                    <motion.div 
                      initial={{ width: 0 }}
                      animate={{ width: `${percentage}%` }}
                      transition={{ duration: 1, ease: "easeOut" }}
                      style={{ 
                        height: "100%", 
                        background: "linear-gradient(90deg, var(--green-mid), var(--green-light))", 
                        borderRadius: "99px" 
                      }} 
                    />
                  </div>
                </div>
              );
            })
          )}
        </div>
      </motion.div>
      
      {/* Required CSS for the custom switch/pulse */}
      <style dangerouslySetInnerHTML={{__html: `
        @keyframes pulse {
          0% { box-shadow: 0 0 0 0 rgba(16, 185, 129, 0.7); }
          70% { box-shadow: 0 0 0 10px rgba(16, 185, 129, 0); }
          100% { box-shadow: 0 0 0 0 rgba(16, 185, 129, 0); }
        }
        .switch {
          position: relative;
          display: inline-block;
          width: 44px;
          height: 24px;
        }
        .switch input { 
          opacity: 0;
          width: 0;
          height: 0;
        }
        .slider {
          position: absolute;
          cursor: pointer;
          top: 0; left: 0; right: 0; bottom: 0;
          background-color: var(--slate-light);
          transition: .4s;
        }
        .slider:before {
          position: absolute;
          content: "";
          height: 18px;
          width: 18px;
          left: 3px;
          bottom: 3px;
          background-color: white;
          transition: .4s;
          box-shadow: 0 2px 4px rgba(0,0,0,0.1);
        }
        input:checked + .slider {
          background-color: var(--green-mid);
        }
        input:checked + .slider:before {
          transform: translateX(20px);
        }
        .slider.round {
          border-radius: 24px;
        }
        .slider.round:before {
          border-radius: 50%;
        }
      `}} />
    </motion.div>
  );
}
