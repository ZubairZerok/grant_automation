import { NextResponse } from "next/server";

export const dynamic = "force-dynamic";

export async function GET() {
  try {
    const controller = new AbortController();
    const timeoutId = setTimeout(() => controller.abort(), 1500);

    const res = await fetch("http://127.0.0.1:8000/api/health", {
      signal: controller.signal,
      cache: "no-store",
    });
    clearTimeout(timeoutId);

    if (res.ok) {
      const data = await res.json().catch(() => ({}));
      return NextResponse.json({ running: true, details: data });
    }
    return NextResponse.json({ running: false, status: res.status });
  } catch (error: any) {
    return NextResponse.json({ running: false, error: error?.message || "Connection refused" });
  }
}
