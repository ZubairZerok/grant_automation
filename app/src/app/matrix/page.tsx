"use client";
import { useState, useEffect, useRef, Suspense } from "react";
import { motion, AnimatePresence } from "framer-motion";
import { Table, Search, Settings2, Download, Copy, Play, Loader2, XCircle, ChevronRight, CheckCircle2, FileText, CheckCircle, ShieldAlert, FileSearch, FolderKanban } from "lucide-react";
import { api } from "@/lib/api";
import { useSearchParams } from "next/navigation";

function MatrixContent() {
  const [query, setQuery] = useState("");
  const [papers, setPapers] = useState<any[]>([]);
  const [selectedPaperIds, setSelectedPaperIds] = useState<string[]>([]);
  const [isSearching, setIsSearching] = useState(false);
  
  // Matrix state
  const [columns, setColumns] = useState<string[]>(["Research Objective", "Methodology", "Key Findings", "Limitations"]);
  const [newColumn, setNewColumn] = useState("");
  const [matrixId, setMatrixId] = useState<string | null>(null);
  const [matrixData, setMatrixData] = useState<Record<string, any>>({}); // { paperId: { colName: { extracted_value, supporting_evidence, confidence, is_verified } } }
  
  const [isExtracting, setIsExtracting] = useState(false);
  const [status, setStatus] = useState("");
  const [error, setError] = useState("");
  
  const [inspectorCell, setInspectorCell] = useState<{ paperId: string, colName: string, paperTitle: string } | null>(null);
  const abortControllerRef = useRef<AbortController | null>(null);

  // Project linking
  const searchParams = useSearchParams();
  const initProjectId = searchParams.get('projectId');
  const [projects, setProjects] = useState<any[]>([]);
  const [selectedProjectId, setSelectedProjectId] = useState<string>(initProjectId || "");

  const handleSearch = async (searchTerm?: string) => {
    const q = searchTerm !== undefined ? searchTerm : query;
    setIsSearching(true);
    try {
      const res = await api.search({ q: q.trim(), limit: 15 });
      setPapers(res.results || []);
    } catch (e) {
      console.error(e);
    } finally {
      setIsSearching(false);
    }
  };

  const initMatrixId = searchParams.get('matrixId');

  useEffect(() => {
    let alive = true;
    // Load projects to attach matrix to
    api.getProjects().then(res => {
      if (alive && res) {
        setProjects(res);
        setSelectedProjectId(prev => prev || (res.length > 0 ? res[0].id : ""));
      }
    }).catch(console.error);

    if (initMatrixId) {
      // Re-open a saved matrix: restore its columns, papers and extracted cells.
      api.getMatrix(initMatrixId).then((m: any) => {
        if (!alive) return;
        setMatrixId(m.id || initMatrixId);
        if (m.project_id) setSelectedProjectId(m.project_id);
        const cols: string[] = (m.columns || []).map((c: any) => (typeof c === "string" ? c : c.column_name || c.name)).filter(Boolean);
        if (cols.length) setColumns(cols);
        const restored: Record<string, any> = {};
        for (const cell of m.cells || []) {
          (restored[cell.paper_id] ||= {})[cell.column_name] = { ...cell, is_verified: Boolean(cell.is_verified) };
        }
        setMatrixData(restored);
        setPapers(m.papers || []);
        setSelectedPaperIds((m.papers || []).map((p: any) => p.id));
      }).catch(() => alive && setError("Could not load the saved matrix."));
    } else {
      api.search({ q: "", limit: 15 }).then(res => alive && setPapers(res.results || [])).catch(console.error);
    }
    return () => { alive = false; };
  }, [initMatrixId]);

  const togglePaperSelect = (id: string) => {
    setSelectedPaperIds(prev => prev.includes(id) ? prev.filter(p => p !== id) : [...prev, id]);
  };

  const handleAddColumn = () => {
    if (newColumn.trim() && !columns.includes(newColumn.trim())) {
      setColumns([...columns, newColumn.trim()]);
      setNewColumn("");
    }
  };

  const removeColumn = (col: string) => {
    setColumns(columns.filter(c => c !== col));
  };

  const handleExtract = async () => {
    if (selectedPaperIds.length === 0) {
      setError("Please select at least one paper.");
      return;
    }
    if (columns.length === 0) {
      setError("Please add at least one column.");
      return;
    }
    
    setIsExtracting(true);
    setError("");
    setMatrixData({});
    
    if (abortControllerRef.current) {
      abortControllerRef.current.abort();
    }
    abortControllerRef.current = new AbortController();

    try {
      let mId = matrixId;
      if (!mId) {
        const res = await api.createMatrix({ 
          title: `Matrix for: ${query || 'Recent Search'}`, 
          project_id: selectedProjectId 
        });
        mId = res.matrix_id;
        setMatrixId(mId);
      }

      await api.extractMatrixStream(
        { matrix_id: mId!, paper_ids: selectedPaperIds, columns },
        abortControllerRef.current.signal,
        (statusMsg) => setStatus(statusMsg),
        (data) => {
          setMatrixData(prev => {
            const paperData = { ...(prev[data.paper_id] || {}) };
            data.cells.forEach(cell => {
              paperData[cell.column_name] = {
                ...cell,
                is_verified: false
              };
            });
            return { ...prev, [data.paper_id]: paperData };
          });
        },
        (err) => setError(err)
      );
    } catch (err: any) {
      if (err.name !== 'AbortError') {
        setError(err.message || "An error occurred during extraction.");
      }
    } finally {
      setIsExtracting(false);
      setStatus("");
      abortControllerRef.current = null;
    }
  };

  const handleCancel = () => {
    if (abortControllerRef.current) {
      abortControllerRef.current.abort();
      setIsExtracting(false);
      abortControllerRef.current = null;
      setStatus("Extraction cancelled.");
    }
  };

  const markVerified = (paperId: string, colName: string) => {
    // Copy each level instead of mutating the previous state object.
    setMatrixData(prev => {
      const cell = prev[paperId]?.[colName];
      if (!cell) return prev;
      return { ...prev, [paperId]: { ...prev[paperId], [colName]: { ...cell, is_verified: true } } };
    });
    setInspectorCell(null);
  };

  const exportCSV = () => {
    let csv = "Paper Title," + columns.join(",") + "\n";
    selectedPaperIds.forEach(pId => {
      const pData = papers.find(x => x.id === pId);
      const title = pData ? `"${pData.title.replace(/"/g, '""')}"` : '"Unknown Paper"';
      const row = [title];
      
      columns.forEach(col => {
        const cell = matrixData[pId]?.[col];
        const val = (cell && cell.extracted_value) ? String(cell.extracted_value).replace(/"/g, '""') : "";
        row.push(`"${val}"`);
      });
      csv += row.join(",") + "\n";
    });

    const blob = new Blob([csv], { type: 'text/csv;charset=utf-8;' });
    const url = URL.createObjectURL(blob);
    const a = document.createElement('a');
    a.href = url;
    a.download = `Evidence_Matrix_${new Date().toISOString().slice(0,10)}.csv`;
    a.click();
  };

  return (
    <div className="fade-in" style={{ display: "flex", flexDirection: "column", height: "calc(100vh - 60px)", gap: "1.5rem" }}>
      <header style={{ display: "flex", justifyContent: "space-between", alignItems: "flex-end" }}>
        <div>
          <h1 style={{ fontSize: "2.2rem", fontWeight: 800, color: "var(--ink)", marginBottom: "0.2rem", display: "flex", alignItems: "center", gap: 12 }}>
            <Table size={32} style={{ color: "var(--green-mid)" }} />
            Agricultural Evidence Matrix
          </h1>
          <p style={{ color: "var(--slate)", fontSize: "1.1rem" }}>
            Extract structured evidence from research papers into a verifiable data grid.
          </p>
        </div>
        
        {/* Project Selector */}
        <div style={{ display: "flex", alignItems: "center", gap: 10, background: "var(--glass-bg)", padding: "10px 16px", borderRadius: "var(--radius)", border: "1px solid var(--glass-border)" }}>
          <FolderKanban size={16} style={{ color: "var(--slate)" }} />
          <span style={{ fontSize: "0.85rem", fontWeight: 700, color: "var(--slate)", textTransform: "uppercase" }}>Link to Project:</span>
          <select 
            value={selectedProjectId} 
            onChange={e => setSelectedProjectId(e.target.value)}
            disabled={!!matrixId} // Disable if already linked/created
            style={{ padding: "4px 8px", borderRadius: "var(--radius-sm)", border: "1px solid var(--glass-border)", background: "var(--surface)", outline: "none", fontSize: "0.9rem" }}
          >
            {projects.map(p => (
              <option key={p.id} value={p.id}>{p.title}</option>
            ))}
          </select>
        </div>
      </header>

      <div className="responsive-split-grid-350">
        
        {/* LEFT PANE: Search & Selection */}
        <div className="glass" style={{ display: "flex", flexDirection: "column", padding: "1.5rem", overflowY: "auto", gap: "1.5rem" }}>
          <div>
            <label style={{ display: "flex", alignItems: "center", gap: 6, fontSize: "0.85rem", fontWeight: 700, color: "var(--slate)", textTransform: "uppercase", letterSpacing: "0.05em", marginBottom: 8 }}>
              <Search size={14} /> Search Papers
            </label>
            <div style={{ display: "flex", gap: "8px" }}>
              <input 
                type="text"
                placeholder="E.g., Climate impact on rice yield..."
                value={query}
                onChange={e => setQuery(e.target.value)}
                onKeyDown={e => e.key === 'Enter' && handleSearch()}
                style={{
                  flex: 1, padding: "0.75rem", borderRadius: "var(--radius)", 
                  border: "1px solid var(--glass-border)", background: "var(--surface)", 
                  color: "var(--ink)", outline: "none", fontSize: "0.95rem"
                }}
              />
              <button className="btn btn-green" onClick={() => handleSearch()} style={{ padding: "0 1rem" }}>
                {isSearching ? <Loader2 size={18} className="animate-spin" /> : "Find"}
              </button>
            </div>
          </div>

          <div style={{ flex: 1, overflowY: "auto", display: "flex", flexDirection: "column", gap: 8 }}>
            {isSearching ? (
              [1, 2, 3, 4, 5].map(i => (
                <div key={i} style={{ padding: "12px", border: "1px solid var(--glass-border)", borderRadius: "var(--radius)", background: "var(--surface)" }}>
                  <div style={{ width: "80%", height: "14px", background: "var(--slate-light)", borderRadius: 4, opacity: 0.5, marginBottom: 8 }} className="animate-pulse" />
                  <div style={{ width: "60%", height: "14px", background: "var(--slate-light)", borderRadius: 4, opacity: 0.5, marginBottom: 12 }} className="animate-pulse" />
                  <div style={{ width: "30%", height: "10px", background: "var(--slate-light)", borderRadius: 4, opacity: 0.5 }} className="animate-pulse" />
                </div>
              ))
            ) : (
              papers.map(p => {
                const isSelected = selectedPaperIds.includes(p.id);
                return (
                  <div 
                    key={p.id} 
                    onClick={() => togglePaperSelect(p.id)}
                    style={{
                      padding: "12px", border: `1px solid ${isSelected ? 'var(--green-mid)' : 'var(--glass-border)'}`,
                      borderRadius: "var(--radius)", background: isSelected ? "var(--green-light)" : "var(--surface)",
                      cursor: "pointer", transition: "all 0.2s"
                    }}
                    className="hover-card"
                  >
                    <div style={{ display: "flex", justifyContent: "space-between", alignItems: "flex-start", marginBottom: 4 }}>
                      <h4 style={{ fontSize: "0.9rem", fontWeight: 700, color: isSelected ? "var(--green-dark)" : "var(--ink)", display: "-webkit-box", WebkitLineClamp: 2, WebkitBoxOrient: "vertical", overflow: "hidden" }}>{p.title}</h4>
                      {isSelected && <CheckCircle2 size={16} style={{ color: "var(--green-mid)", flexShrink: 0, marginLeft: 8 }} />}
                    </div>
                    <p style={{ fontSize: "0.8rem", color: "var(--gray)" }}>{p.year} &middot; {p.journal}</p>
                  </div>
                );
              })
            )}
            {papers.length === 0 && !isSearching && (
              <div style={{ textAlign: "center", color: "var(--slate)", padding: "2rem", opacity: 0.6 }}>
                <FileSearch size={32} style={{ margin: "0 auto", marginBottom: 12 }} />
                <p>Search for papers to add to your evidence matrix.</p>
              </div>
            )}
          </div>
        </div>

        {/* RIGHT PANE: Matrix & Inspector */}
        <div className="glass" style={{ display: "flex", flexDirection: "column", overflow: "hidden", position: "relative" }}>
          
          <div style={{ padding: "1.25rem 1.5rem", borderBottom: "1px solid var(--glass-border)", display: "flex", justifyContent: "space-between", alignItems: "center", background: "var(--glass-bg)", zIndex: 10 }}>
            <div>
              <h2 style={{ fontSize: "1.2rem", fontWeight: 700, display: "flex", alignItems: "center", gap: 8, color: "var(--ink)" }}>
                <Settings2 size={20} style={{ color: "var(--slate)" }} /> Data Extraction Columns
              </h2>
            </div>
            <div style={{ display: "flex", gap: "8px" }}>
              <input 
                type="text" placeholder="Add custom column..." 
                value={newColumn} onChange={e => setNewColumn(e.target.value)}
                onKeyDown={e => e.key === 'Enter' && handleAddColumn()}
                style={{ padding: "6px 12px", borderRadius: "var(--radius-sm)", border: "1px solid var(--glass-border)", background: "var(--surface)", fontSize: "0.85rem", outline: "none" }}
              />
              <button className="btn btn-ghost" onClick={handleAddColumn} style={{ padding: "6px 12px", fontSize: "0.85rem", background: "var(--surface)", border: "1px solid var(--glass-border)" }}>Add</button>
            </div>
          </div>

          <div style={{ padding: "1rem 1.5rem", background: "var(--surface)", display: "flex", gap: 8, flexWrap: "wrap", borderBottom: "1px solid var(--glass-border)" }}>
            {columns.map(col => (
              <span key={col} style={{ padding: "4px 10px", background: "var(--slate-light)", color: "var(--slate-dark)", fontSize: "0.85rem", fontWeight: 600, borderRadius: 99, display: "flex", alignItems: "center", gap: 6, border: "1px solid var(--glass-border)" }}>
                {col} <XCircle size={14} style={{ cursor: "pointer", opacity: 0.7 }} onClick={() => removeColumn(col)} />
              </span>
            ))}
          </div>

          <div style={{ display: "flex", justifyContent: "space-between", padding: "1rem 1.5rem", background: "var(--glass-bg)", borderBottom: "1px solid var(--glass-border)", alignItems: "center" }}>
            <div style={{ fontSize: "0.9rem", color: "var(--slate)", fontWeight: 600 }}>
              {selectedPaperIds.length} Papers Selected
            </div>
            <div style={{ display: "flex", gap: 12, alignItems: "center" }}>
              {Object.keys(matrixData).length > 0 && (
                <button onClick={exportCSV} className="btn btn-ghost" style={{ padding: "8px 16px", fontSize: "0.85rem", fontWeight: 600, display: "flex", alignItems: "center", gap: 6 }}>
                  <Download size={14} /> Export CSV
                </button>
              )}
              {isExtracting ? (
                 <button onClick={handleCancel} className="btn" style={{ padding: "8px 16px", background: "var(--danger)", color: "white", fontSize: "0.9rem", fontWeight: 600, display: "flex", alignItems: "center", gap: 8, border: "none" }}>
                   <XCircle size={16} /> Cancel
                 </button>
              ) : (
                <button onClick={handleExtract} disabled={selectedPaperIds.length === 0} className="btn btn-green" style={{ padding: "8px 16px", fontSize: "0.9rem", fontWeight: 600, display: "flex", alignItems: "center", gap: 8, opacity: selectedPaperIds.length === 0 ? 0.5 : 1 }}>
                  <Play size={16} /> Extract Matrix Data
                </button>
              )}
            </div>
          </div>

          {/* Matrix Grid Area */}
          <div style={{ flex: 1, overflow: "auto", position: "relative", background: "var(--surface)" }}>
            
            {(isExtracting || status) && (
              <div style={{ padding: "12px 24px", background: "var(--green-light)", color: "var(--green-dark)", fontSize: "0.9rem", fontWeight: 600, display: "flex", alignItems: "center", gap: 12, borderBottom: "1px solid var(--green-mid)" }}>
                <Loader2 size={16} className="animate-spin" /> {status}
              </div>
            )}
            
            {error && (
              <div style={{ padding: "12px 24px", background: "rgba(239, 68, 68, 0.1)", color: "var(--danger)", fontSize: "0.9rem", fontWeight: 600, borderBottom: "1px solid rgba(239, 68, 68, 0.2)" }}>
                {error}
              </div>
            )}

            <table style={{ width: "100%", borderCollapse: "collapse", minWidth: "800px" }}>
              <thead style={{ position: "sticky", top: 0, zIndex: 5, background: "var(--glass-bg)", boxShadow: "0 1px 2px rgba(0,0,0,0.05)" }}>
                <tr>
                  <th style={{ padding: "12px 16px", textAlign: "left", fontSize: "0.85rem", color: "var(--slate)", fontWeight: 700, borderBottom: "2px solid var(--glass-border)", width: "250px", textTransform: "uppercase", letterSpacing: "0.05em" }}>Paper</th>
                  {columns.map(col => (
                    <th key={col} style={{ padding: "12px 16px", textAlign: "left", fontSize: "0.85rem", color: "var(--slate)", fontWeight: 700, borderBottom: "2px solid var(--glass-border)", minWidth: "200px", textTransform: "uppercase", letterSpacing: "0.05em" }}>
                      {col}
                    </th>
                  ))}
                </tr>
              </thead>
              <tbody>
                {selectedPaperIds.map(pId => {
                  const pData = papers.find(x => x.id === pId);
                  const pTitle = pData ? pData.title : "Unknown Paper";
                  const extracted = matrixData[pId] || {};
                  
                  return (
                    <tr key={pId} style={{ borderBottom: "1px solid var(--glass-border)", transition: "background 0.2s" }} className="matrix-row">
                      <td style={{ padding: "16px", fontSize: "0.9rem", fontWeight: 600, color: "var(--ink)", verticalAlign: "top", background: "var(--surface)" }}>
                        <div style={{ display: "-webkit-box", WebkitLineClamp: 3, WebkitBoxOrient: "vertical", overflow: "hidden" }}>
                          {pTitle}
                        </div>
                        {pData && <div style={{ fontSize: "0.75rem", color: "var(--gray)", marginTop: 6, fontWeight: 400 }}>{pData.year}</div>}
                      </td>
                      
                      {columns.map(col => {
                        const cell = extracted[col];
                        return (
                          <td 
                            key={col} 
                            style={{ padding: "12px 16px", verticalAlign: "top", cursor: "pointer", position: "relative" }}
                            onClick={() => { if(cell) setInspectorCell({ paperId: pId, colName: col, paperTitle: pTitle }); }}
                          >
                            {!cell ? (
                              <div style={{ color: "var(--gray)", fontSize: "0.85rem", fontStyle: "italic", opacity: 0.5 }}>-</div>
                            ) : (
                              <div style={{ 
                                padding: "8px 12px", 
                                borderRadius: "6px", 
                                background: cell.is_verified ? "var(--green-light)" : "var(--slate-light)",
                                border: `1px solid ${cell.is_verified ? 'var(--green-mid)' : 'transparent'}`,
                                fontSize: "0.9rem", color: cell.is_verified ? "var(--green-dark)" : "var(--ink)",
                                transition: "all 0.2s"
                              }}>
                                <div style={{ display: "-webkit-box", WebkitLineClamp: 4, WebkitBoxOrient: "vertical", overflow: "hidden", lineHeight: 1.5 }}>
                                  {cell.extracted_value}
                                </div>
                                <div style={{ display: "flex", justifyContent: "space-between", marginTop: 8, fontSize: "0.75rem", fontWeight: 700 }}>
                                  <span style={{ 
                                    color: cell.confidence === 'High' ? 'var(--green-mid)' : cell.confidence === 'Moderate' ? '#f59e0b' : 'var(--danger)',
                                    display: "flex", alignItems: "center", gap: 4
                                  }}>
                                    {cell.confidence === 'Low' && <ShieldAlert size={12} />}
                                    {cell.confidence} Conf.
                                  </span>
                                  {cell.is_verified && <span style={{ color: "var(--green-mid)", display: "flex", alignItems: "center", gap: 4 }}><CheckCircle size={12} /> Verified</span>}
                                </div>
                              </div>
                            )}
                          </td>
                        );
                      })}
                    </tr>
                  );
                })}
                {selectedPaperIds.length === 0 && (
                  <tr>
                    <td colSpan={columns.length + 1} style={{ textAlign: "center", padding: "4rem", color: "var(--gray)", fontSize: "0.95rem" }}>
                      Select papers and extract data to view the matrix.
                    </td>
                  </tr>
                )}
              </tbody>
            </table>
          </div>

          {/* Evidence Inspector Drawer */}
          <AnimatePresence>
            {inspectorCell && (
              <motion.div 
                initial={{ x: "100%" }} animate={{ x: 0 }} exit={{ x: "100%" }} transition={{ type: "spring", damping: 25, stiffness: 200 }}
                style={{ 
                  position: "absolute", top: 0, right: 0, bottom: 0, width: "400px", 
                  background: "var(--surface)", borderLeft: "1px solid var(--glass-border)", 
                  boxShadow: "-10px 0 25px rgba(0,0,0,0.05)", zIndex: 50, display: "flex", flexDirection: "column" 
                }}
              >
                <div style={{ padding: "16px 24px", borderBottom: "1px solid var(--glass-border)", display: "flex", justifyContent: "space-between", alignItems: "center", background: "var(--glass-bg)" }}>
                  <h3 style={{ fontSize: "1.1rem", fontWeight: 700, color: "var(--ink)", display: "flex", alignItems: "center", gap: 8 }}>
                    <FileText size={18} style={{ color: "var(--green-mid)" }} /> Evidence Inspector
                  </h3>
                  <XCircle size={20} style={{ color: "var(--slate)", cursor: "pointer" }} onClick={() => setInspectorCell(null)} />
                </div>
                
                <div style={{ padding: "24px", flex: 1, overflowY: "auto", display: "flex", flexDirection: "column", gap: "1.5rem" }}>
                  <div>
                    <div style={{ fontSize: "0.75rem", fontWeight: 700, color: "var(--slate)", textTransform: "uppercase", letterSpacing: "0.05em", marginBottom: 6 }}>Paper</div>
                    <div style={{ fontSize: "0.95rem", fontWeight: 600, color: "var(--ink)" }}>{inspectorCell.paperTitle}</div>
                  </div>
                  
                  <div>
                    <div style={{ fontSize: "0.75rem", fontWeight: 700, color: "var(--slate)", textTransform: "uppercase", letterSpacing: "0.05em", marginBottom: 6 }}>Column</div>
                    <div style={{ fontSize: "1rem", fontWeight: 700, color: "var(--green-dark)" }}>{inspectorCell.colName}</div>
                  </div>
                  
                  {matrixData[inspectorCell.paperId] && matrixData[inspectorCell.paperId][inspectorCell.colName] && (
                    <>
                      <div>
                        <div style={{ fontSize: "0.75rem", fontWeight: 700, color: "var(--slate)", textTransform: "uppercase", letterSpacing: "0.05em", marginBottom: 6 }}>Extracted Value</div>
                        <div style={{ padding: "12px", background: "var(--glass-bg)", borderRadius: "var(--radius)", fontSize: "0.95rem", color: "var(--ink)", border: "1px solid var(--glass-border)", lineHeight: 1.6 }}>
                          {matrixData[inspectorCell.paperId][inspectorCell.colName].extracted_value}
                        </div>
                      </div>
                      
                      <div>
                        <div style={{ fontSize: "0.75rem", fontWeight: 700, color: "var(--slate)", textTransform: "uppercase", letterSpacing: "0.05em", marginBottom: 6 }}>Supporting Evidence (Provenance)</div>
                        <div style={{ padding: "12px", background: "var(--slate-light)", borderRadius: "var(--radius)", fontSize: "0.9rem", color: "var(--slate-dark)", borderLeft: "4px solid var(--slate)", fontStyle: "italic", lineHeight: 1.6 }}>
                          &ldquo;{matrixData[inspectorCell.paperId][inspectorCell.colName].supporting_evidence}&rdquo;
                        </div>
                      </div>
                      
                      <div style={{ marginTop: "auto", display: "flex", flexDirection: "column", gap: 12, paddingTop: 20 }}>
                        <button 
                          onClick={() => markVerified(inspectorCell.paperId, inspectorCell.colName)}
                          className="btn btn-green"
                          style={{ width: "100%", padding: "12px", display: "flex", justifyContent: "center", gap: 8, fontWeight: 700, opacity: matrixData[inspectorCell.paperId][inspectorCell.colName].is_verified ? 0.5 : 1 }}
                          disabled={matrixData[inspectorCell.paperId][inspectorCell.colName].is_verified}
                        >
                          <CheckCircle2 size={18} /> {matrixData[inspectorCell.paperId][inspectorCell.colName].is_verified ? "Verified" : "Mark as Verified"}
                        </button>
                      </div>
                    </>
                  )}
                </div>
              </motion.div>
            )}
          </AnimatePresence>

        </div>
      </div>
    </div>
  );
}

export default function MatrixPage() {
  return (
    <Suspense fallback={<div style={{ padding: "4rem", textAlign: "center", color: "var(--slate)" }}>Loading Evidence Matrix...</div>}>
      <MatrixContent />
    </Suspense>
  );
}

