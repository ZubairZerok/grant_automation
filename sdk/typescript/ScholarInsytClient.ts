/**
 * ScholarInsytClient.ts
 * =====================
 * Lightweight, zero-dependency client SDK for the second Antigravity SaaS codebase.
 * Enables direct querying of the remote ScholarInsyt Business Intelligence API
 * without cloning or downloading the 1.84 GB dataset into your Git repository.
 * 
 * Usage:
 *   import { ScholarInsytClient } from './ScholarInsytClient';
 *   const client = new ScholarInsytClient({ baseUrl: 'https://your-api.onrender.com' });
 *   const ecosystem = await client.getResearchToolsEcosystem();
 */

export interface ResearchDomain {
  id: string;
  name: string;
  slug: string;
  description: string;
  icon: string;
  display_order: number;
  product_count?: number;
  idea_count?: number;
  paper_count?: number;
}

export interface ResearchFeature {
  id: string;
  module_id: string;
  name: string;
  description?: string;
  display_order?: number;
}

export interface ResearchModule {
  id: string;
  product_id: string;
  name: string;
  description?: string;
  features?: string[] | ResearchFeature[];
}

export interface ResearchProduct {
  id: string;
  domain_id: string;
  name: string;
  short_name: string;
  slug: string;
  tier: "S" | "A" | "B";
  headline: string;
  problem_statement: string;
  target_users: string;
  purpose: string;
  differentiator: string;
  complexity: string;
  commercial_potential: string;
  feasibility: string;
  revenue_model: string;
  data_ai_requirements: string;
  integrations: string;
  mvp_scope: string;
  expansion_path: string;
  domain_name?: string;
  domain_slug?: string;
  domain_icon?: string;
  absorbed_idea_count?: number;
  origin_paper_count?: number;
  total_citations?: number;
  modules?: ResearchModule[];
}

export interface CommercialOpportunity {
  id: number;
  type: string;
  idea: string;
  target_customers: string;
  revenue_model: string;
  tech_stack: string;
  feasibility: string;
  impact: string;
  paper_count?: number;
}

export interface ClientConfig {
  baseUrl: string;
  apiKey?: string;
  fetchFn?: typeof fetch;
}

export class ScholarInsytClient {
  private baseUrl: string;
  private apiKey?: string;
  private fetch: typeof fetch;

  constructor(config: ClientConfig) {
    this.baseUrl = config.baseUrl.replace(/\/$/, "");
    this.apiKey = config.apiKey;
    this.fetch = config.fetchFn || (typeof window !== "undefined" ? window.fetch.bind(window) : fetch);
  }

  private async request<T>(path: string, options: RequestInit = {}): Promise<T> {
    const headers: Record<string, string> = {
      "Content-Type": "application/json",
      ...(options.headers as Record<string, string> || {}),
    };

    if (this.apiKey) {
      headers["X-API-Key"] = this.apiKey;
      headers["Authorization"] = `Bearer ${this.apiKey}`;
    }

    const url = `${this.baseUrl}${path.startsWith("/") ? path : `/${path}`}`;
    const res = await this.fetch(url, { ...options, headers });

    if (!res.ok) {
      const errorText = await res.text().catch(() => "");
      throw new Error(`ScholarInsyt API Error [${res.status}]: ${errorText || res.statusText}`);
    }

    return res.json();
  }

  /** Fetch global high-level system metrics */
  async getGlobalStats() {
    return this.request<{
      total_papers: number;
      total_citations: number;
      total_authors: number;
      total_topics: number;
      total_biz_ideas: number;
      total_saas_ideas: number;
      total_gaps: number;
      total_institutions: number;
    }>("/api/stats/global");
  }

  /** Fetch the complete Research Tools Business Ecosystem (11 Domains, 13 Products) */
  async getResearchToolsEcosystem(params?: { domain?: string; tier?: string; q?: string }) {
    const qs = new URLSearchParams(params as Record<string, string> || {}).toString();
    return this.request<{
      domains: ResearchDomain[];
      products: ResearchProduct[];
      stats: {
        total_ideas_fused: number;
        total_products: number;
        total_domains: number;
        total_modules: number;
        total_features: number;
        tier_counts: Record<string, number>;
        status_counts: Record<string, number>;
      };
    }>(`/api/business/research-tools/ecosystem${qs ? `?${qs}` : ""}`);
  }

  /** Fetch deep architectural specification of a single Research Product */
  async getProductDetail(slugOrId: string, params?: { q?: string; status?: string; page?: number; limit?: number }) {
    const qs = new URLSearchParams(params as Record<string, any> || {}).toString();
    return this.request<ResearchProduct & {
      modules: ResearchModule[];
      absorbed_ideas: Array<{
        opp_id: number;
        idea: string;
        mapping_status: string;
        rationale: string;
        feature_name?: string;
        paper_id?: string;
        paper_title?: string;
      }>;
      pagination: { total: number; page: number; total_pages: number };
    }>(`/api/business/research-tools/products/${encodeURIComponent(slugOrId)}${qs ? `?${qs}` : ""}`);
  }

  /** Query 66,700+ raw commercialization opportunities */
  async getCommercialOpportunities(params?: {
    q?: string;
    type?: string;
    feasibility?: string;
    impact?: string;
    page?: number;
    limit?: number;
  }) {
    const qs = new URLSearchParams(params as Record<string, any> || {}).toString();
    return this.request<{
      total: number;
      total_pages: number;
      current_page: number;
      results: CommercialOpportunity[];
      type_counts: Array<{ type: string; count: number }>;
    }>(`/api/business${qs ? `?${qs}` : ""}`);
  }

  /** Fuse multiple research ideas into an integrated startup plan */
  async mergeIdeas(oppIds: number[]) {
    return this.request<{ merged_idea: any }>("/api/business/merge", {
      method: "POST",
      body: JSON.stringify({ opp_ids: oppIds }),
    });
  }

  /** Search 31,726 scientific papers via FTS5 */
  async searchPapers(params: {
    q?: string;
    topic?: string;
    institution?: string;
    min_citations?: number;
    year_from?: number;
    year_to?: number;
    page?: number;
    limit?: number;
  }) {
    const qs = new URLSearchParams(params as Record<string, any> || {}).toString();
    return this.request<{ total: number; results: any[] }>(`/api/search?${qs}`);
  }
}
