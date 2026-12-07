"use client";

import { useEffect, useState, useRef, useMemo, Suspense, useCallback } from "react";
import { Activity, Share2, Search, SlidersHorizontal, X, ArrowRight, BookOpen } from "lucide-react";
import dynamic from 'next/dynamic';
import { apiFetch } from "../../lib/api";
import { motion, AnimatePresence } from "framer-motion";
import { useRouter } from "next/navigation";

const ForceGraph2D = dynamic(() => import('react-force-graph-2d'), { ssr: false });

function GraphPageContent() {
  const router = useRouter();
  const [data, setData] = useState<{ nodes: any[]; links: any[] } | null>(null);
  const [loading, setLoading] = useState(true);
  const [dimensions, setDimensions] = useState({ width: 800, height: 600 });
  const containerRef = useRef<HTMLDivElement>(null);
  const fgRef = useRef<any>(null);
  
  // Controls
  const [minPapers, setMinPapers] = useState(5);
  const [searchQuery, setSearchQuery] = useState("");
  const [hoverNode, setHoverNode] = useState<any>(null);
  const [selectedNode, setSelectedNode] = useState<any>(null);

  // Fetch Data
  const fetchData = useCallback(async (min: number) => {
    setLoading(true);
    try {
      const res = await apiFetch(`/api/graph?min_papers=${min}`);
      setData(res);
    } catch (err) {
      console.error("Failed to load graph data", err);
    } finally {
      setLoading(false);
    }
  }, []);

  useEffect(() => {
    fetchData(minPapers);
  }, [fetchData, minPapers]);

  // Resize
  useEffect(() => {
    const handleResize = () => {
      if (containerRef.current) {
        setDimensions({
          width: containerRef.current.offsetWidth,
          height: containerRef.current.offsetHeight
        });
      }
    };
    handleResize();
    window.addEventListener('resize', handleResize);
    return () => window.removeEventListener('resize', handleResize);
  }, [loading]);

  // Filter Data based on Search
  const displayData = useMemo(() => {
    if (!data) return { nodes: [], links: [] };
    if (!searchQuery) return data;
    
    const q = searchQuery.toLowerCase();
    const filteredNodes = data.nodes.filter(n => n.name.toLowerCase().includes(q));
    const filteredIds = new Set(filteredNodes.map(n => n.id));
    
    // Also include neighbors of matched nodes
    const finalNodes = new Set(filteredNodes);
    const finalLinks = data.links.filter(l => {
      const srcId = typeof l.source === 'object' ? l.source.id : l.source;
      const tgtId = typeof l.target === 'object' ? l.target.id : l.target;
      
      if (filteredIds.has(srcId) || filteredIds.has(tgtId)) {
        if (!filteredIds.has(srcId)) finalNodes.add(data.nodes.find(n => n.id === srcId));
        if (!filteredIds.has(tgtId)) finalNodes.add(data.nodes.find(n => n.id === tgtId));
        return true;
      }
      return false;
    });

    return { nodes: Array.from(finalNodes), links: finalLinks };
  }, [data, searchQuery]);

  // Node Styling
  const colorScale = (group: number) => group === 1 ? "#10b981" : "#3b82f6";

  const handleNodeClick = useCallback((node: any) => {
    setSelectedNode(node);
    // Center camera on node
    if (fgRef.current) {
      fgRef.current.centerAt(node.x, node.y, 1000);
      fgRef.current.zoom(8, 2000);
    }
  }, []);

  const drawNode = useCallback((node: any, ctx: CanvasRenderingContext2D, globalScale: number) => {
    const isTopic = node.group === 1;
    const isSelected = selectedNode?.id === node.id;
    const isHovered = hoverNode?.id === node.id;
    
    // Dim non-hovered/non-selected nodes
    const isActive = !hoverNode && !selectedNode ? true : 
                     (isHovered || isSelected || 
                      data?.links.some((l: any) => 
                        (l.source.id === node.id && (l.target.id === hoverNode?.id || l.target.id === selectedNode?.id)) ||
                        (l.target.id === node.id && (l.source.id === hoverNode?.id || l.source.id === selectedNode?.id))
                      ));

    const color = isTopic ? "rgba(16, 185, 129, 1)" : "rgba(59, 130, 246, 1)";
    const size = Math.max(3, Math.sqrt(node.value) * 1.5);
    
    ctx.beginPath();
    ctx.arc(node.x, node.y, size, 0, 2 * Math.PI, false);
    ctx.fillStyle = isActive ? color : "rgba(100, 116, 139, 0.2)";
    ctx.fill();

    // Glow effect for active nodes
    if (isActive) {
      ctx.shadowColor = color;
      ctx.shadowBlur = 10;
      ctx.lineWidth = 1.5;
      ctx.strokeStyle = "#ffffff";
      ctx.stroke();
      ctx.shadowBlur = 0; // reset
    }

    // Text Label
    const showLabel = isActive && (globalScale > 2 || isSelected || isHovered || node.value > 50);
    if (showLabel) {
      const fontSize = Math.max(3, 12 / globalScale);
      ctx.font = `${fontSize}px Inter, sans-serif`;
      ctx.textAlign = 'center';
      ctx.textBaseline = 'middle';
      ctx.fillStyle = isActive ? (document.documentElement.classList.contains('dark') ? '#e2e8f0' : '#1e293b') : 'rgba(100, 116, 139, 0.3)';
      ctx.fillText(node.name, node.x, node.y + size + fontSize);
    }
  }, [hoverNode, selectedNode, data]);

  return (
    <div style={{ display: "flex", flexDirection: "column", height: "calc(100vh - 2rem)", gap: "1rem", position: "relative" }}>
      <header style={{ display: "flex", justifyContent: "space-between", alignItems: "flex-end" }}>
        <div>
          <h1 style={{ fontSize: "2rem", fontWeight: 800, color: "var(--ink)", marginBottom: "0.25rem" }}>
            Knowledge Graph
          </h1>
          <p style={{ color: "var(--slate)", fontSize: "1rem" }}>
            Macro-level mapping of Topics and Institutions.
          </p>
        </div>
        
        {/* Controls */}
        <div style={{ display: "flex", gap: "1rem", alignItems: "center" }}>
          <div className="search-box" style={{ position: "relative" }}>
            <Search size={16} style={{ position: "absolute", left: 12, top: "50%", transform: "translateY(-50%)", color: "var(--slate)" }} />
            <input 
              type="text" 
              placeholder="Find node..." 
              value={searchQuery}
              onChange={(e) => setSearchQuery(e.target.value)}
              style={{
                padding: "8px 16px 8px 36px",
                borderRadius: "8px",
                border: "1px solid var(--glass-border)",
                background: "var(--surface)",
                color: "var(--ink)",
                outline: "none",
                width: "200px"
              }}
            />
          </div>
          <div style={{ display: "flex", alignItems: "center", gap: "8px", background: "var(--surface)", padding: "6px 12px", borderRadius: "8px", border: "1px solid var(--glass-border)" }}>
            <SlidersHorizontal size={14} color="var(--slate)" />
            <span style={{ fontSize: "0.85rem", color: "var(--slate)", fontWeight: 500 }}>Min Papers:</span>
            <input 
              type="number" 
              value={minPapers}
              onChange={(e) => setMinPapers(Number(e.target.value))}
              min={1}
              style={{ width: "50px", border: "none", background: "transparent", color: "var(--ink)", fontWeight: 700, outline: "none" }}
            />
          </div>
        </div>
      </header>

      <div 
        ref={containerRef}
        style={{ 
          flex: 1, 
          position: "relative",
          borderRadius: "16px",
          overflow: "hidden",
          border: "1px solid var(--glass-border)",
          background: "var(--bg-gradient)",
          boxShadow: "var(--shadow-sm)"
        }}
      >
        {loading ? (
          <div style={{ display: "flex", alignItems: "center", justifyContent: "center", height: "100%" }}>
            <Activity size={32} className="animate-spin" color="var(--green-mid)" />
          </div>
        ) : displayData.nodes.length > 0 ? (
          <ForceGraph2D
            ref={fgRef}
            width={dimensions.width}
            height={dimensions.height}
            graphData={displayData}
            nodeLabel={() => ""} // Custom drawing handles labels
            nodeCanvasObject={drawNode}
            nodePointerAreaPaint={(node, color, ctx) => {
              ctx.fillStyle = color;
              const size = Math.max(3, Math.sqrt(node.value as number) * 1.5) + 4;
              ctx.beginPath();
              ctx.arc(node.x as number, node.y as number, size, 0, 2 * Math.PI, false);
              ctx.fill();
            }}
            linkColor={(link: any) => {
              const isActive = hoverNode ? (link.source.id === hoverNode.id || link.target.id === hoverNode.id) : true;
              return isActive ? "rgba(100, 116, 139, 0.25)" : "rgba(100, 116, 139, 0.05)";
            }}
            linkWidth={(link: any) => Math.max(0.5, Math.sqrt(link.value) / 2)}
            linkDirectionalParticles={(link: any) => Math.min(5, Math.max(1, link.value / 10))}
            linkDirectionalParticleSpeed={0.005}
            linkDirectionalParticleWidth={2}
            linkDirectionalParticleColor={() => "rgba(16, 185, 129, 0.8)"}
            onNodeClick={handleNodeClick}
            onNodeHover={setHoverNode}
            onBackgroundClick={() => setSelectedNode(null)}
            backgroundColor="transparent"
            d3AlphaDecay={0.05}
            d3VelocityDecay={0.2}
          />
        ) : (
          <div style={{ height: "100%", display: "flex", alignItems: "center", justifyContent: "center", color: "var(--slate)" }}>
            No nodes match the current filters.
          </div>
        )}

        {/* Legend */}
        <div style={{
          position: "absolute",
          bottom: "20px",
          left: "20px",
          background: "var(--surface)",
          padding: "12px",
          borderRadius: "12px",
          boxShadow: "var(--shadow-md)",
          border: "1px solid var(--glass-border)",
          display: "flex",
          flexDirection: "column",
          gap: "8px",
          backdropFilter: "blur(10px)"
        }}>
          <div style={{ display: "flex", alignItems: "center", gap: "8px", fontSize: "0.85rem", fontWeight: 600, color: "var(--ink)" }}>
            <div style={{ width: 12, height: 12, borderRadius: "50%", background: "#10b981" }} /> Research Topic
          </div>
          <div style={{ display: "flex", alignItems: "center", gap: "8px", fontSize: "0.85rem", fontWeight: 600, color: "var(--ink)" }}>
            <div style={{ width: 12, height: 12, borderRadius: "50%", background: "#3b82f6" }} /> Institution
          </div>
        </div>

        {/* Side Panel */}
        <AnimatePresence>
          {selectedNode && (
            <motion.div
              initial={{ x: "100%", opacity: 0 }}
              animate={{ x: 0, opacity: 1 }}
              exit={{ x: "100%", opacity: 0 }}
              transition={{ type: "spring", damping: 25, stiffness: 200 }}
              style={{
                position: "absolute",
                top: 0, right: 0, bottom: 0,
                width: "380px",
                background: "var(--surface)",
                borderLeft: "1px solid var(--glass-border)",
                boxShadow: "-10px 0 30px rgba(0,0,0,0.1)",
                padding: "1.5rem",
                overflowY: "auto",
                zIndex: 50,
                backdropFilter: "blur(20px)"
              }}
            >
              <div style={{ display: "flex", justifyContent: "space-between", alignItems: "flex-start", marginBottom: "1.5rem" }}>
                <div>
                  <span style={{ 
                    fontSize: "0.75rem", fontWeight: 700, textTransform: "uppercase", letterSpacing: "1px", 
                    color: selectedNode.group === 1 ? "#10b981" : "#3b82f6",
                    display: "inline-block", marginBottom: "0.5rem"
                  }}>
                    {selectedNode.type}
                  </span>
                  <h2 style={{ fontSize: "1.5rem", fontWeight: 800, color: "var(--ink)", lineHeight: 1.2 }}>
                    {selectedNode.name}
                  </h2>
                </div>
                <button 
                  onClick={() => setSelectedNode(null)}
                  style={{ background: "transparent", border: "none", cursor: "pointer", color: "var(--slate)", padding: "4px" }}
                >
                  <X size={20} />
                </button>
              </div>

              <div style={{ display: "grid", gridTemplateColumns: "1fr 1fr", gap: "1rem", marginBottom: "2rem" }}>
                <div style={{ background: "var(--bg-main)", padding: "1rem", borderRadius: "8px", border: "1px solid var(--glass-border)", textAlign: "center" }}>
                  <div style={{ fontSize: "1.5rem", fontWeight: 800, color: "var(--ink)" }}>{selectedNode.value?.toLocaleString()}</div>
                  <div style={{ fontSize: "0.75rem", color: "var(--slate)", fontWeight: 600, textTransform: "uppercase" }}>Total Papers</div>
                </div>
                {selectedNode.group === 1 && (
                  <div style={{ background: "var(--bg-main)", padding: "1rem", borderRadius: "8px", border: "1px solid var(--glass-border)", textAlign: "center" }}>
                    <div style={{ fontSize: "1.5rem", fontWeight: 800, color: "var(--ink)" }}>{selectedNode.avg_citations?.toFixed(1) || "0"}</div>
                    <div style={{ fontSize: "0.75rem", color: "var(--slate)", fontWeight: 600, textTransform: "uppercase" }}>Avg. Citations</div>
                  </div>
                )}
              </div>

              <h3 style={{ fontSize: "1rem", fontWeight: 700, color: "var(--ink)", marginBottom: "1rem", display: "flex", alignItems: "center", gap: "8px" }}>
                <Share2 size={16} color="var(--slate)" /> Top Connections
              </h3>
              
              <div style={{ display: "flex", flexDirection: "column", gap: "8px" }}>
                {displayData.links
                  .filter((l: any) => l.source.id === selectedNode.id || l.target.id === selectedNode.id)
                  .sort((a: any, b: any) => b.value - a.value)
                  .slice(0, 10)
                  .map((l: any, i) => {
                    const isSource = l.source.id === selectedNode.id;
                    const connectedNode = isSource ? l.target : l.source;
                    return (
                      <button 
                        key={i}
                        onClick={() => handleNodeClick(connectedNode)}
                        style={{
                          display: "flex", justifyContent: "space-between", alignItems: "center",
                          padding: "10px 12px", background: "var(--bg-main)", border: "1px solid var(--glass-border)",
                          borderRadius: "8px", cursor: "pointer", textAlign: "left"
                        }}
                      >
                        <div style={{ display: "flex", alignItems: "center", gap: "8px", overflow: "hidden" }}>
                          <div style={{ width: 8, height: 8, borderRadius: "50%", flexShrink: 0, background: connectedNode.group === 1 ? "#10b981" : "#3b82f6" }} />
                          <span style={{ fontSize: "0.85rem", fontWeight: 600, color: "var(--ink)", whiteSpace: "nowrap", overflow: "hidden", textOverflow: "ellipsis" }}>
                            {connectedNode.name}
                          </span>
                        </div>
                        <span style={{ fontSize: "0.8rem", color: "var(--slate)", fontWeight: 700, marginLeft: "8px" }}>{l.value}</span>
                      </button>
                    )
                  })}
              </div>

              <button 
                className="btn btn-green"
                onClick={() => {
                  if (selectedNode.group === 1) router.push(`/topics/${selectedNode.id}`);
                  else router.push(`/institutions/${selectedNode.id}`);
                }}
                style={{ width: "100%", marginTop: "2rem", display: "flex", alignItems: "center", justifyContent: "center", gap: "8px" }}
              >
                <BookOpen size={16} /> View Full Profile
              </button>
            </motion.div>
          )}
        </AnimatePresence>
      </div>
    </div>
  );
}

export default function GraphPage() {
  return (
    <Suspense fallback={
      <div style={{ display: "flex", justifyContent: "center", padding: "4rem", color: "var(--green-mid)" }}>
        <Activity size={32} className="animate-spin" />
      </div>
    }>
      <GraphPageContent />
    </Suspense>
  );
}
