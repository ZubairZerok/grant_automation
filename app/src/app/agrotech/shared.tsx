"use client";

import Link from "next/link";
import type { CSSProperties } from "react";
import {
  Bot, Cog, Radio, Cpu, Dna, Wrench, Layers, Quote, Calendar, BookOpen,
  type LucideIcon,
} from "lucide-react";
import styles from "./agrotech.module.css";

/* ── Types mirrored from /api/agrotech ─────────────────────────────── */
export type PillarId = "robotics" | "agromecha" | "sensing" | "digital" | "bio";

export interface Pillar {
  id: PillarId;
  label: string;
  short: string;
  icon: string;
  color: string;
  tagline: string;
  count?: number;
  hardware_count?: number;
  high_high?: number;
  avg_score_pct?: number;
}

export interface Track {
  id: string;
  label: string;
  pillar: PillarId;
  count?: number;
  avg_score_pct?: number;
}

export interface IdeaCard {
  id: number;
  idea: string;
  category: string;
  raw_type: string;
  sector: string;
  pillar: PillarId;
  tracks: string[];
  is_hardware: boolean;
  feasibility: string;
  impact: string;
  score: number;
  score_pct: number;
  paper_count: number;
  max_citations: number;
  latest_year: number | null;
  target_customers: string;
  revenue_model: string;
  tech_chips: string[];
  top_paper_title: string;
  flagship_suite: string | null;
  similarity?: number;
}

/* The two pillars this section exists for. */
export const FOCUS_PILLARS: PillarId[] = ["robotics", "agromecha"];

/* Fallback metadata so cards render even before /taxonomy resolves. */
export const PILLAR_FALLBACK: Record<PillarId, Pillar> = {
  robotics: { id: "robotics", label: "Robotics & Autonomy", short: "Robotics", icon: "bot", color: "#7c3aed", tagline: "" },
  agromecha: { id: "agromecha", label: "AgroMecha & Machinery", short: "AgroMecha", icon: "cog", color: "#ea580c", tagline: "" },
  sensing: { id: "sensing", label: "Smart Sensing & IoT", short: "Sensing & IoT", icon: "radio", color: "#0284c7", tagline: "" },
  digital: { id: "digital", label: "Digital AgroTech", short: "Digital", icon: "cpu", color: "#16a34a", tagline: "" },
  bio: { id: "bio", label: "Bio-AgroTech", short: "Bio-AgroTech", icon: "dna", color: "#db2777", tagline: "" },
};

const ICONS: Record<string, LucideIcon> = { bot: Bot, cog: Cog, radio: Radio, cpu: Cpu, dna: Dna };

export function PillarIcon({ icon, size = 16 }: { icon: string; size?: number }) {
  const Icon = ICONS[icon] || Layers;
  return <Icon size={size} strokeWidth={2.2} aria-hidden />;
}

export const accent = (color: string): CSSProperties => ({ ["--accent" as string]: color });

export const nf = new Intl.NumberFormat("en-US");

/**
 * Ideas are stored as one long pitch sentence.  Derive a scannable product
 * name from its head: drop the leading verb/article and cut at the first
 * clause boundary ("A low-cost solar rice dryer for smallholders that…" →
 * "Low-cost solar rice dryer").
 */
// Mirrors engine/agrotech_taxonomy.idea_head so titles match the classifier's notion of "the product".
const LEAD_VERB =
  /^(?:(?:commercial )?(?:design|develop|build|manufacture|produce)(?: and | & )(?:sell|sale of|market|license|distribute)|commercial (?:manufacture|production) and sale of|commerciali[sz]e|build|develop|launch|create|manufacture|produce|offer|sell|establish|design|introduce|deploy|provide|set up|license|market|formulate)\s+/i;
const HEAD_CUT =
  /\s(?:that|which|for|to|with|using|by|where|as|enabling|providing|offering|combining|integrating|designed|built|based|powered|targeting|aimed|allowing|so|bundled|licensed|formulated|sized|retrofitted|tailored|optimi[sz]ed|sold|delivered|deployed|equipped|paired|linked|marketed|adapted|trained|calibrated|validated|suited)\s|[,;:(]|\s[—–-]\s/i;

export function ideaTitle(idea: string): string {
  let head = (idea || "").trim().replace(LEAD_VERB, "").replace(/^(?:an?|the)\s+/i, "");
  const cut = head.search(HEAD_CUT);
  if (cut > 14) head = head.slice(0, cut);
  head = head.trim().replace(/\s+(?:and|or|&|plus|with)$/i, "");
  if (head.length > 92) head = head.slice(0, 90).replace(/\s+\S*$/, "") + "…";
  return head.charAt(0).toUpperCase() + head.slice(1);
}

export function ScoreRing({ pct, color, size = 52, stroke = 5, label = "SCORE" }: {
  pct: number; color: string; size?: number; stroke?: number; label?: string;
}) {
  const r = (size - stroke) / 2;
  const c = 2 * Math.PI * r;
  const clamped = Math.max(0, Math.min(100, pct || 0));
  return (
    <div className={styles.scoreRing} style={{ width: size, height: size }} role="img" aria-label={`Venture score ${clamped} out of 100`}>
      <svg width={size} height={size}>
        <circle cx={size / 2} cy={size / 2} r={r} fill="none" stroke="rgba(148,163,184,0.25)" strokeWidth={stroke} />
        <circle
          cx={size / 2}
          cy={size / 2}
          r={r}
          fill="none"
          stroke={color}
          strokeWidth={stroke}
          strokeLinecap="round"
          strokeDasharray={`${(clamped / 100) * c} ${c}`}
        />
      </svg>
      <div className={styles.scoreRingLabel} style={{ fontSize: size * 0.3 }}>
        {clamped}
        {size >= 48 && <small>{label}</small>}
      </div>
    </div>
  );
}

export function PillarBadge({ pillar }: { pillar: Pillar }) {
  return (
    <span className={styles.pillarBadge} style={accent(pillar.color)}>
      <PillarIcon icon={pillar.icon} size={12} />
      {pillar.short}
    </span>
  );
}

export function IdeaCardView({ idea, pillars, trackLabels }: {
  idea: IdeaCard;
  pillars: Record<string, Pillar>;
  trackLabels: Record<string, string>;
}) {
  const pillar = pillars[idea.pillar] || PILLAR_FALLBACK[idea.pillar] || PILLAR_FALLBACK.digital;
  return (
    <Link href={`/agrotech/${idea.id}`} className={styles.ideaCard} style={accent(pillar.color)}>
      <div className={styles.ideaTop}>
        <div style={{ display: "flex", flexDirection: "column", gap: 8, minWidth: 0 }}>
          <div className={styles.ideaTags}>
            <PillarBadge pillar={pillar} />
            {idea.is_hardware && (
              <span className={`${styles.miniTag} ${styles.miniTagHw}`}><Wrench size={10} /> Hardware</span>
            )}
            {idea.flagship_suite && (
              <span className={`${styles.miniTag} ${styles.miniTagSuite}`}><Layers size={10} /> Suite</span>
            )}
          </div>
          <h3 className={styles.ideaTitle}>{ideaTitle(idea.idea)}</h3>
        </div>
        <ScoreRing pct={idea.score_pct} color={pillar.color} />
      </div>

      <p className={styles.ideaText}>{idea.idea}</p>

      <div className={styles.techRow}>
        {idea.tracks.slice(0, 3).map((t) => (
          <span key={t} className={styles.miniTag}>{trackLabels[t] || t}</span>
        ))}
      </div>

      {idea.tech_chips?.length > 0 && (
        <div className={styles.techRow}>
          {idea.tech_chips.slice(0, 4).map((chip) => (
            <span key={chip} className={styles.techChip} title={chip}>{chip}</span>
          ))}
          {idea.tech_chips.length > 4 && <span className={styles.techChip}>+{idea.tech_chips.length - 4}</span>}
        </div>
      )}

      {idea.top_paper_title && (
        <div className={styles.evidenceLine}>
          <BookOpen size={12} style={{ flexShrink: 0, marginTop: 2 }} />
          <span title={idea.top_paper_title}>{idea.top_paper_title}</span>
        </div>
      )}

      <div className={styles.ideaFooter}>
        <span className={styles.fiPill} title="Feasibility · Impact">
          {idea.feasibility || "?"} feas. · {idea.impact || "?"} impact
        </span>
        <span style={{ display: "inline-flex", gap: 10 }}>
          <span title="Citations of the strongest supporting paper"><Quote size={11} /> {nf.format(idea.max_citations || 0)}</span>
          {idea.latest_year ? <span title="Latest evidence year"><Calendar size={11} /> {idea.latest_year}</span> : null}
        </span>
      </div>
    </Link>
  );
}

export function IdeaGridSkeleton({ n = 6 }: { n?: number }) {
  return (
    <div className={styles.ideaGrid} aria-busy="true" aria-label="Loading ideas">
      {Array.from({ length: n }).map((_, i) => (
        <div key={i} className={`skeleton ${styles.skelCard}`} />
      ))}
    </div>
  );
}
