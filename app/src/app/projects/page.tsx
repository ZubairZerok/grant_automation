"use client";
import { useState, useEffect } from "react";
import { motion, AnimatePresence } from "framer-motion";
import { FolderKanban, Plus, BookOpen, Table, FileText, CheckCircle2, ChevronRight, Clock, StickyNote, Layers, Sparkles } from "lucide-react";
import { api } from "@/lib/api";
import { useRouter } from "next/navigation";
import Modal from "@/components/Modal";

export default function ProjectsPage() {
  const router = useRouter();
  const [projects, setProjects] = useState<any[]>([]);
  const [selectedProjectId, setSelectedProjectId] = useState<string | null>(null);
  const [activeProject, setActiveProject] = useState<any | null>(null);
  const [activeTab, setActiveTab] = useState<"overview" | "papers" | "matrices" | "reviews" | "notes">("overview");

  // New Project Form
  const [isCreating, setIsCreating] = useState(false);
  const [newTitle, setNewTitle] = useState("");
  const [newTopic, setNewTopic] = useState("");
  
  // Research Note State
  const [notes, setNotes] = useState<any[]>([]);
  const [newNote, setNewNote] = useState("");


  const loadProjects = async () => {
    try {
      const res = await api.getProjects();
      if (res && res.length > 0) {
        setProjects(res);
        setSelectedProjectId(res[0].id);
        loadProjectDetail(res[0].id);
      } else {
        // Create initial default project if empty
        const created = await api.createProject({ title: "Climate-Smart Rice Production in Bangladesh", research_topic: "Agronomy & Salinity" });
        setProjects([created]);
        setSelectedProjectId(created.id);
        loadProjectDetail(created.id);
      }
    } catch (e) {
      console.error(e);
    }
  };

  const loadProjectDetail = async (id: string) => {
    try {
      const proj = await api.getProject(id);
      setActiveProject(proj);
      if (proj && proj.notes) {
        setNotes(proj.notes);
      } else {
        setNotes([]);
      }
    } catch (e) {
      console.error(e);
    }
  };

  useEffect(() => {
    loadProjects();
  }, []);

  const handleCreateProject = async () => {
    if (!newTitle.trim()) return;
    try {
      const created = await api.createProject({ title: newTitle.trim(), research_topic: newTopic.trim() || "General Agriculture" });
      setProjects([created, ...projects]);
      setSelectedProjectId(created.id);
      loadProjectDetail(created.id);
      setIsCreating(false);
      setNewTitle("");
      setNewTopic("");
    } catch (e) {
      console.error(e);
    }
  };

  const handleAddNote = async () => {
    if (newNote.trim() && selectedProjectId) {
      try {
        const added = await api.addProjectNote(selectedProjectId, newNote.trim());
        setNotes([added, ...notes]);
        setNewNote("");
      } catch (e) {
        console.error(e);
      }
    }
  };

  return (
    <div className="fade-in" style={{ display: "flex", flexDirection: "column", gap: "1.5rem", height: "calc(100vh - 60px)" }}>
      
      {/* Header Bar */}
      <header style={{ display: "flex", justifyContent: "space-between", alignItems: "center" }}>
        <div>
          <h1 style={{ fontSize: "2.2rem", fontWeight: 800, color: "var(--ink)", marginBottom: "0.2rem", display: "flex", alignItems: "center", gap: 12 }}>
            <FolderKanban size={32} style={{ color: "var(--green-mid)" }} />
            Research Projects Workspace
          </h1>
          <p style={{ color: "var(--slate)", fontSize: "1.05rem" }}>
            Persistent project memory. ScholarINSYT retains your literature, evidence matrices, and research context.
          </p>
        </div>

        <button 
          onClick={() => setIsCreating(true)}
          className="btn btn-green"
          style={{ padding: "0.75rem 1.25rem", fontSize: "0.95rem", fontWeight: 700, display: "flex", alignItems: "center", gap: 8 }}
        >
          <Plus size={18} /> New Research Project
        </button>
      </header>

      {/* Main Workspace Split View */}
      <div className="responsive-split-grid-300">
        
        {/* LEFT: Projects Selector */}
        <div className="glass" style={{ display: "flex", flexDirection: "column", padding: "1.25rem", gap: "1rem", overflowY: "auto" }}>
          <div style={{ fontSize: "0.85rem", fontWeight: 800, color: "var(--slate)", textTransform: "uppercase", letterSpacing: "0.05em" }}>
            Your Active Projects ({projects.length})
          </div>

          <div style={{ display: "flex", flexDirection: "column", gap: 8 }}>
            {projects.map(p => {
              const isSelected = selectedProjectId === p.id;
              return (
                <div
                  key={p.id}
                  onClick={() => {
                    setSelectedProjectId(p.id);
                    loadProjectDetail(p.id);
                  }}
                  style={{
                    padding: "14px", borderRadius: "var(--radius)", cursor: "pointer",
                    background: isSelected ? "var(--green-light)" : "var(--surface)",
                    border: `1px solid ${isSelected ? 'var(--green-mid)' : 'var(--glass-border)'}`,
                    transition: "all 0.2s"
                  }}
                >
                  <h4 style={{ fontSize: "0.95rem", fontWeight: 700, color: isSelected ? "var(--green-dark)" : "var(--ink)", marginBottom: 4 }}>{p.title}</h4>
                  <div style={{ fontSize: "0.75rem", color: "var(--slate)", display: "flex", justifyContent: "space-between", alignItems: "center" }}>
                    <span>{p.research_topic}</span>
                    <Clock size={12} />
                  </div>
                </div>
              );
            })}
          </div>
        </div>

        {/* RIGHT: Active Project View */}
        <div className="glass" style={{ display: "flex", flexDirection: "column", overflow: "hidden" }}>
          
          {/* Project Header & Navigation Tabs */}
          {activeProject && (
            <div style={{ borderBottom: "1px solid var(--glass-border)", background: "var(--glass-bg)" }}>
              <div style={{ padding: "1.5rem", borderBottom: "1px solid var(--glass-border)" }}>
                <span style={{ padding: "3px 10px", background: "var(--green-light)", color: "var(--green-dark)", borderRadius: 99, fontSize: "0.75rem", fontWeight: 700 }}>
                  {activeProject.research_topic || "Agronomy"}
                </span>
                <h2 style={{ fontSize: "1.6rem", fontWeight: 800, color: "var(--ink)", marginTop: 8 }}>
                  {activeProject.title}
                </h2>
              </div>

              {/* Navigation Tabs */}
              <div style={{ display: "flex", padding: "0 1.5rem" }}>
                {[
                  { id: "overview", label: "Overview", icon: Layers },
                  { id: "papers", label: "Library Papers", icon: BookOpen },
                  { id: "matrices", label: "Evidence Matrices", icon: Table },
                  { id: "reviews", label: "Literature Reviews", icon: FileText },
                  { id: "notes", label: "Research Notes", icon: StickyNote },
                ].map(tab => {
                  const isActive = activeTab === tab.id;
                  const Icon = tab.icon;
                  return (
                    <button
                      key={tab.id}
                      onClick={() => setActiveTab(tab.id as any)}
                      style={{
                        padding: "1rem 1.25rem", border: "none", background: "none", cursor: "pointer",
                        fontSize: "0.9rem", fontWeight: isActive ? 800 : 600,
                        color: isActive ? "var(--green-dark)" : "var(--slate)",
                        borderBottom: isActive ? "3px solid var(--green-mid)" : "3px solid transparent",
                        display: "flex", alignItems: "center", gap: 8, transition: "all 0.2s"
                      }}
                    >
                      <Icon size={16} /> {tab.label}
                    </button>
                  );
                })}
              </div>
            </div>
          )}

          {/* Tab Content */}
          <div style={{ flex: 1, overflowY: "auto", padding: "1.5rem", background: "var(--surface)" }}>
            
            {activeTab === "overview" && (
              <div style={{ display: "flex", flexDirection: "column", gap: "1.5rem" }}>
                <div style={{ padding: "1.5rem", background: "linear-gradient(135deg, rgba(16,185,129,0.06), rgba(5,150,105,0.02))", borderRadius: "var(--radius)", border: "1px solid rgba(16,185,129,0.15)" }}>
                  <h3 style={{ fontSize: "1.1rem", fontWeight: 800, color: "var(--ink)", marginBottom: 8, display: "flex", alignItems: "center", gap: 8 }}>
                    <Sparkles size={18} style={{ color: "var(--green-mid)" }} /> Research Context & Memory
                  </h3>
                  <p style={{ fontSize: "0.95rem", color: "var(--slate-dark)", lineHeight: 1.6 }}>
                    ScholarINSYT maintains ongoing context for <strong>{activeProject?.title}</strong>. 
                    Any literature reviews, AI agent queries, or matrices created within this project will automatically inherit this domain context.
                  </p>
                </div>

                <div style={{ display: "grid", gridTemplateColumns: "1fr 1fr 1fr", gap: "1rem" }}>
                  <div style={{ padding: "1.25rem", background: "var(--glass-bg)", borderRadius: "var(--radius)", border: "1px solid var(--glass-border)" }}>
                    <div style={{ fontSize: "0.85rem", color: "var(--slate)", fontWeight: 700 }}>Saved Papers</div>
                    <div style={{ fontSize: "1.8rem", fontWeight: 800, color: "var(--ink)", marginTop: 4 }}>
                      {activeProject?.papers?.length || 0}
                    </div>
                  </div>

                  <div style={{ padding: "1.25rem", background: "var(--glass-bg)", borderRadius: "var(--radius)", border: "1px solid var(--glass-border)" }}>
                    <div style={{ fontSize: "0.85rem", color: "var(--slate)", fontWeight: 700 }}>Evidence Matrices</div>
                    <div style={{ fontSize: "1.8rem", fontWeight: 800, color: "var(--green-dark)", marginTop: 4 }}>
                      {activeProject?.matrices?.length || 0}
                    </div>
                  </div>

                  <div style={{ padding: "1.25rem", background: "var(--glass-bg)", borderRadius: "var(--radius)", border: "1px solid var(--glass-border)" }}>
                    <div style={{ fontSize: "0.85rem", color: "var(--slate)", fontWeight: 700 }}>Research Notes</div>
                    <div style={{ fontSize: "1.8rem", fontWeight: 800, color: "var(--ink)", marginTop: 4 }}>
                      {notes.length}
                    </div>
                  </div>
                </div>
              </div>
            )}

            {activeTab === "papers" && (
              <div style={{ display: "flex", flexDirection: "column", gap: "1rem" }}>
                <div style={{ display: "flex", justifyContent: "space-between", alignItems: "center" }}>
                  <h3 style={{ fontSize: "1.1rem", fontWeight: 800, color: "var(--ink)" }}>Saved Literature</h3>
                  <button onClick={() => router.push("/discover")} className="btn btn-green" style={{ fontSize: "0.85rem", padding: "6px 12px" }}>
                    + Discover Papers
                  </button>
                </div>

                {activeProject?.papers && activeProject.papers.length > 0 ? (
                  <div style={{ display: "flex", flexDirection: "column", gap: 12 }}>
                    {activeProject.papers.map((p: any) => (
                      <div key={p.id} style={{ padding: "1.25rem", background: "var(--glass-bg)", borderRadius: "var(--radius)", border: "1px solid var(--glass-border)" }}>
                        <h4 style={{ fontSize: "1rem", fontWeight: 700, color: "var(--ink)" }}>{p.title}</h4>
                        <p style={{ fontSize: "0.85rem", color: "var(--slate)", marginTop: 4 }}>{p.year} &middot; {p.journal}</p>
                      </div>
                    ))}
                  </div>
                ) : (
                  <div style={{ textAlign: "center", padding: "3rem", background: "var(--glass-bg)", borderRadius: "var(--radius)", color: "var(--slate)" }}>
                     <BookOpen size={32} style={{ margin: "0 auto 12px auto", opacity: 0.5 }} />
                     <p>No papers saved to this project yet.</p>
                  </div>
                )}
              </div>
            )}

            {activeTab === "matrices" && (
              <div style={{ display: "flex", flexDirection: "column", gap: "1rem" }}>
                <div style={{ display: "flex", justifyContent: "space-between", alignItems: "center" }}>
                  <h3 style={{ fontSize: "1.1rem", fontWeight: 800, color: "var(--ink)" }}>Project Evidence Matrices</h3>
                  <button onClick={() => router.push(`/matrix?projectId=${activeProject.id}`)} className="btn btn-green" style={{ fontSize: "0.85rem", padding: "6px 12px" }}>
                    + Build New Matrix
                  </button>
                </div>

                {activeProject?.matrices && activeProject.matrices.length > 0 ? (
                  activeProject.matrices.map((m: any) => (
                    <div key={m.id} style={{ padding: "1.25rem", background: "var(--glass-bg)", borderRadius: "var(--radius)", border: "1px solid var(--glass-border)", display: "flex", justifyContent: "space-between", alignItems: "center" }}>
                      <div>
                        <h4 style={{ fontSize: "1rem", fontWeight: 700, color: "var(--ink)" }}>{m.title}</h4>
                        <p style={{ fontSize: "0.85rem", color: "var(--slate)", marginTop: 4 }}>Data Matrix</p>
                      </div>
                      <button onClick={() => router.push(`/matrix?projectId=${encodeURIComponent(activeProject.id)}&matrixId=${encodeURIComponent(m.id)}`)} className="btn btn-ghost" style={{ fontSize: "0.85rem" }}>Open Matrix &rarr;</button>
                    </div>
                  ))
                ) : (
                  <div style={{ textAlign: "center", padding: "3rem", background: "var(--glass-bg)", borderRadius: "var(--radius)", color: "var(--slate)" }}>
                     <Table size={32} style={{ margin: "0 auto 12px auto", opacity: 0.5 }} />
                     <p>No matrices created for this project yet.</p>
                  </div>
                )}
              </div>
            )}

            {activeTab === "notes" && (
              <div style={{ display: "flex", flexDirection: "column", gap: "1rem" }}>
                <div style={{ display: "flex", gap: 10 }}>
                  <input 
                    type="text" placeholder="Add a quick research note..."
                    value={newNote} onChange={e => setNewNote(e.target.value)}
                    onKeyDown={e => e.key === 'Enter' && handleAddNote()}
                    style={{ flex: 1, padding: "0.75rem", borderRadius: "var(--radius-sm)", border: "1px solid var(--glass-border)", background: "var(--surface)", outline: "none" }}
                  />
                  <button className="btn btn-green" onClick={handleAddNote}>Add Note</button>
                </div>

                <div style={{ display: "flex", flexDirection: "column", gap: 10, marginTop: 12 }}>
                  {notes.map((noteObj: any, idx: number) => {
                    const content = typeof noteObj === 'string' ? noteObj : noteObj.content;
                    const dateStr = noteObj?.created_at ? new Date(noteObj.created_at).toLocaleDateString() : "";
                    return (
                      <div key={noteObj.id || idx} style={{ padding: "1rem", background: "var(--glass-bg)", borderRadius: "var(--radius)", borderLeft: "4px solid var(--green-mid)", fontSize: "0.95rem", color: "var(--ink)", display: "flex", justifyContent: "space-between", alignItems: "flex-start" }}>
                        <div>{content}</div>
                        {dateStr && <span style={{ fontSize: "0.75rem", color: "var(--gray)", marginLeft: 12 }}>{dateStr}</span>}
                      </div>
                    );
                  })}
                  {notes.length === 0 && (
                    <div style={{ textAlign: "center", color: "var(--slate)", padding: "2rem", opacity: 0.6 }}>
                      No research notes added yet.
                    </div>
                  )}
                </div>
              </div>
            )}

          </div>

        </div>

      </div>

      {/* Create Modal */}
      <Modal
        isOpen={isCreating}
        onClose={() => setIsCreating(false)}
        title="Create New Research Project"
        subtitle="Set up a workspace to track papers, matrices, and synthesis."
        maxWidth="450px"
        footer={
          <>
            <button className="btn btn-ghost" onClick={() => setIsCreating(false)}>Cancel</button>
            <button className="btn btn-green" onClick={handleCreateProject}>Create Project</button>
          </>
        }
      >
        <div style={{ display: "flex", flexDirection: "column", gap: "1.25rem" }}>
          <div>
            <label style={{ fontSize: "0.85rem", fontWeight: 700, color: "var(--slate)" }}>Project Title</label>
            <input 
              type="text" placeholder="E.g., Salinity Tolerance in Aman Rice"
              value={newTitle} onChange={e => setNewTitle(e.target.value)}
              style={{ width: "100%", padding: "0.75rem", borderRadius: "var(--radius-sm)", border: "1px solid var(--glass-border)", marginTop: 6, outline: "none" }}
            />
          </div>

          <div>
            <label style={{ fontSize: "0.85rem", fontWeight: 700, color: "var(--slate)" }}>Research Topic / Discipline</label>
            <input 
              type="text" placeholder="E.g., Agronomy & Plant Breeding"
              value={newTopic} onChange={e => setNewTopic(e.target.value)}
              style={{ width: "100%", padding: "0.75rem", borderRadius: "var(--radius-sm)", border: "1px solid var(--glass-border)", marginTop: 6, outline: "none" }}
            />
          </div>
        </div>
      </Modal>

    </div>
  );
}
