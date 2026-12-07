import re
with open('app/src/components/Sidebar.tsx', 'r', encoding='utf-8') as f:
    code = f.read()

# Imports
code = code.replace('import { useState } from "react";', 'import { useState, useEffect } from "react";')
code = code.replace('Leaf, ChevronRight, Menu, X, Sparkles', 'Leaf, ChevronRight, ChevronLeft, Menu, X, Sparkles')

# State and Effect
hook_insertion = '''  const router = useRouter();
  const pathname = usePathname();
  const [mobileMenuOpen, setMobileMenuOpen] = useState(false);
  const [isCollapsed, setIsCollapsed] = useState(false);

  useEffect(() => {
    document.documentElement.style.setProperty('--sidebar-width', isCollapsed ? '76px' : '240px');
  }, [isCollapsed]);'''
code = code.replace('''  const router = useRouter();
  const pathname = usePathname();
  const [mobileMenuOpen, setMobileMenuOpen] = useState(false);''', hook_insertion)

# Logo section
logo_orig = '''        <div style={{ display: "flex", alignItems: "center", gap: 10, padding: "0.25rem 0.5rem 1rem" }}>
          <div className="logo-mark">
            <Leaf size={17} />
          </div>
          <div>
            <div style={{ fontWeight: 800, fontSize: "0.95rem", color: "var(--ink)", lineHeight: 1.15 }}>Insyt Intel</div>
            <div style={{ fontSize: "0.64rem", color: "var(--gray)", letterSpacing: "0.08em", textTransform: "uppercase", fontWeight: 600 }}>Research Intelligence</div>
          </div>
        </div>'''

logo_new = '''        <div style={{ position: "relative", display: "flex", alignItems: "center", justifyContent: isCollapsed ? "center" : "space-between", padding: isCollapsed ? "0.25rem 0 1rem" : "0.25rem 0.5rem 1rem" }}>
          <div style={{ display: "flex", alignItems: "center", gap: 10 }}>
            <div className="logo-mark">
              <Leaf size={17} />
            </div>
            {!isCollapsed && (
              <div>
                <div style={{ fontWeight: 800, fontSize: "0.95rem", color: "var(--ink)", lineHeight: 1.15 }}>Insyt Intel</div>
                <div style={{ fontSize: "0.64rem", color: "var(--gray)", letterSpacing: "0.08em", textTransform: "uppercase", fontWeight: 600 }}>Research Intelligence</div>
              </div>
            )}
          </div>
          <button 
            onClick={() => setIsCollapsed(!isCollapsed)}
            style={{ position: "absolute", top: 4, right: isCollapsed ? -24 : -12, background: "white", border: "1px solid rgba(0,0,0,0.1)", borderRadius: "50%", width: 24, height: 24, display: "flex", alignItems: "center", justifyContent: "center", cursor: "pointer", boxShadow: "var(--shadow-sm)", zIndex: 60, color: "var(--gray-dark)" }}>
            {isCollapsed ? <ChevronRight size={14} /> : <ChevronLeft size={14} />}
          </button>
        </div>'''
code = code.replace(logo_orig, logo_new)

# Section label
code = code.replace('<div className="sidebar-section-label">{section.label}</div>', 
                    '{!isCollapsed && <div className="sidebar-section-label">{section.label}</div>}')

# Link text and chevron
link_orig = '''                  <item.icon size={15} strokeWidth={active ? 2.5 : 1.8} />
                  {item.label}
                  {active && (
                    <motion.span layoutId="sidebar-active" style={{ marginLeft: "auto" }} initial={false}>
                      <ChevronRight size={13} />
                    </motion.span>
                  )}'''

link_new = '''                  <div style={{ display: "flex", alignItems: "center", justifyContent: "center", width: 20, height: 20, flexShrink: 0 }}>
                    <item.icon size={isCollapsed ? 18 : 15} strokeWidth={active ? 2.5 : 1.8} />
                  </div>
                  {!isCollapsed && (
                    <>
                      {item.label}
                      {active && (
                        <motion.span layoutId="sidebar-active" style={{ marginLeft: "auto" }} initial={false}>
                          <ChevronRight size={13} />
                        </motion.span>
                      )}
                    </>
                  )}'''
code = code.replace(link_orig, link_new)

# Bottom badge
badge_orig = '''        <div style={{ padding: "0.6rem 0.75rem", borderRadius: 10, background: "var(--green-light)" }}>
          <div style={{ display: "flex", alignItems: "center", gap: 6, marginBottom: 3 }}>
            <Sparkles size={12} color="var(--green-mid)" />
            <span style={{ fontWeight: 700, fontSize: "0.78rem", color: "var(--green-dark)" }}>Insyt Intel</span>
          </div>
          <div style={{ fontSize: "0.68rem", color: "var(--gray)", lineHeight: 1.4 }}>Prototype v1.0 · Bangladesh Agricultural University</div>
        </div>'''

badge_new = '''        {!isCollapsed && (
          <div style={{ padding: "0.6rem 0.75rem", borderRadius: 10, background: "var(--green-light)" }}>
            <div style={{ display: "flex", alignItems: "center", gap: 6, marginBottom: 3 }}>
              <Sparkles size={12} color="var(--green-mid)" />
              <span style={{ fontWeight: 700, fontSize: "0.78rem", color: "var(--green-dark)" }}>Insyt Intel</span>
            </div>
            <div style={{ fontSize: "0.68rem", color: "var(--gray)", lineHeight: 1.4 }}>Prototype v1.0 · Bangladesh Agricultural University</div>
          </div>
        )}'''
code = code.replace(badge_orig, badge_new)

with open('app/src/components/Sidebar.tsx', 'w', encoding='utf-8') as f:
    f.write(code)
