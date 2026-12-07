import "./globals.css";
import Sidebar from "../components/Sidebar";
import { Inter, Outfit } from "next/font/google";
import type { Metadata } from "next";

const inter = Inter({ subsets: ["latin"], variable: "--font-inter" });
const outfit = Outfit({ subsets: ["latin"], variable: "--font-outfit" });

export const metadata: Metadata = {
  title: "ScholarInsyt - Intelligence on Bangladesh Research",
  description: "Bangladesh agricultural research intelligence platform powered by AI. Search 23,000+ papers, discover research gaps, funding opportunities, and commercialization pathways.",
};

export default function RootLayout({ children }: { children: React.ReactNode }) {
  return (
    <html lang="en" className={`${inter.variable} ${outfit.variable}`}>
      <body>
        <div style={{ display: "flex", minHeight: "100vh", width: "100%", overflowX: "hidden" }}>
          <Sidebar />
          <main className="main-content" style={{ flex: 1, minWidth: 0 }}>
            {children}
          </main>
        </div>
      </body>
    </html>
  );
}
