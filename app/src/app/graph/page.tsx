"use client";

import { useEffect, useState, useRef, useMemo, Suspense, useCallback } from "react";
import { Activity, Share2, Search, SlidersHorizontal, X, ArrowRight, BookOpen } from "lucide-react";
import dynamic from 'next/dynamic';
import { forceCollide } from 'd3-force-3d';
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

  // Precomputed neighbour sets + size scale: the old per-node `links.some()`
  // ran 123 × 1,339 checks on every animation frame.
  const { neighbours, maxValue, labelIds } = useMemo(() => {
    const nb = new Map<string, Set<string>>();
    const idOf = (e: any) => (typeof e === "object" ? e.id : e);
    for (const l of displayData.links) {
      const a = idOf(l.source), b = idOf(l.target);
      if (!nb.has(a)) nb.set(a, new Set());
      if (!nb.has(b)) nb.set(b, new Set());
      nb.get(a)!.add(b); nb.get(b)!.add(a);
    }
    const max = Math.max(1, ...displayData.nodes.map((n: any) => n.value || 0));
    // Always label the 8 largest institutions and 12 largest topics.
    const top = (g: number, k: number) => displayData.nodes.filter((n: any) => n.group === g)
      .sort((a: any, b: any) => b.value - a.value).slice(0, k).map((n: any) => n.id);
    return { neighbours: nb, maxValue: max, labelIds: new Set([...top(2, 8), ...top(1, 12)]) };
  }, [displayData]);
  const radius = useCallback((n: any) => 4 + 16 * Math.sqrt((n.value || 0) / maxValue), [maxValue]);

  // Spread the layout out and fit it to the viewport once it settles.  The
  // graph component is loaded lazily, so its ref is often still null when an
  // effect runs: configure the forces from the first engine tick instead.
  const fitted = useRef(false);
  const forcesFor = useRef<unknown>(null);
  useEffect(() => { fitted.current = false; }, [displayData]);
  const configureForces = useCallback(() => {
    const fg = fgRef.current;
    if (!fg || forcesFor.current === displayData) return;
    forcesFor.current = displayData;
    fg.d3Force("charge")?.strength(-260).distanceMax(700);
    fg.d3Force("link")?.distance((l: any) => 60 + 80 / Math.sqrt(l.value || 1)).strength(0.25);
    fg.d3Force("collide", forceCollide((n: any) => radius(n) + 6).iterations(2));
    fg.d3ReheatSimulation?.();
  }, [displayData, radius]);

  const handleNodeClick = useCallback((node: any) => {
    setSelectedNode(node);
    // Center camera on node
    if (fgRef.current) {
      fgRef.current.centerAt(node.x, node.y, 1000);
      fgRef.current.zoom(3, 1200);
    }
  }, []);

  const drawNode = useCallback((node: any, ctx: CanvasRenderingContext2D, globalScale: number) => {
    const isTopic = node.group === 1;
    const isSelected = selectedNode?.id === node.id;
    const isHovered = hoverNode?.id === node.id;
    
    const focus = hoverNode || selectedNode;
    const isActive = !focus || node.id === focus.id || neighbours.get(focus.id)?.has(node.id);

    const color = isTopic ? "rgba(16, 185, 129, 1)" : "rgba(59, 130, 246, 1)";
    const size = radius(node);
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
    const showLabel = isActive && (isSelected || isHovered || globalScale > 2.2 || (focus ? true : labelIds.has(node.id)));
    if (showLabel) {
      const fontSize = (isHovered || isSelected ? 13 : 11) / globalScale;
      ctx.font = `${fontSize}px Inter, sans-serif`;
      ctx.textAlign = 'center';
      ctx.textBaseline = 'middle';
      const label = node.name.length > 34 && !isHovered && !isSelected ? node.name.slice(0, 32) + "…" : node.name;
      const w = ctx.measureText(label).width;
      ctx.fillStyle = "rgba(255,255,255,0.85)";
      ctx.fillRect(node.x - w / 2 - 2 / globalScale, node.y + size + fontSize * 0.35, w + 4 / globalScale, fontSize * 1.3);
      ctx.fillStyle = "#1e293b";
      ctx.fillText(label, node.x, node.y + size + fontSize);
    }
  }, [hoverNode, selectedNode, neighbours, radius, labelIds]);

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
              onChange={(e) => setMinPapers(Math.max(1, Math.min(500, Number(e.target.value) || 1)))}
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
          background: "radial-gradient(circle at 50% 40%, #ffffff 0%, #f8fafc 70%)",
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
              const size = radius(node) + 4;
              ctx.beginPath();
              ctx.arc(node.x as number, node.y as number, size, 0, 2 * Math.PI, false);
              ctx.fill();
            }}
            linkColor={(link: any) => {
              const focus = hoverNode || selectedNode;
              if (!focus) return "rgba(100, 116, 139, 0.12)";
              const on = link.source.id === focus.id || link.target.id === focus.id;
              return on ? "rgba(16, 185, 129, 0.55)" : "rgba(100, 116, 139, 0.04)";
            }}
            linkWidth={(link: any) => Math.min(4, Math.max(0.4, Math.sqrt(link.value) / 4))}
            cooldownTicks={220}
            onEngineTick={configureForces}
            onEngineStop={() => { if (!fitted.current) { fitted.current = true; fgRef.current?.zoomToFit(500, 60); } }}
            onNodeClick={handleNodeClick}
            onNodeHover={setHoverNode}
            onBackgroundClick={() => setSelectedNode(null)}
            backgroundColor="transparent"
            d3AlphaDecay={0.03}
            d3VelocityDecay={0.35}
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
                <div style={{ background: "#f8fafc", padding: "1rem", borderRadius: "8px", border: "1px solid var(--glass-border)", textAlign: "center" }}>
                  <div style={{ fontSize: "1.5rem", fontWeight: 800, color: "var(--ink)" }}>{selectedNode.value?.toLocaleString()}</div>
                  <div style={{ fontSize: "0.75rem", color: "var(--slate)", fontWeight: 600, textTransform: "uppercase" }}>Total Papers</div>
                </div>
                {selectedNode.group === 1 && (
                  <div style={{ background: "#f8fafc", padding: "1rem", borderRadius: "8px", border: "1px solid var(--glass-border)", textAlign: "center" }}>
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
                          padding: "10px 12px", background: "#f8fafc", border: "1px solid var(--glass-border)",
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
