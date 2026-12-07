import { NextResponse } from "next/server";
import { spawn } from "child_process";
import path from "path";
import fs from "fs";

export const dynamic = "force-dynamic";

async function isBackendRunning(): Promise<boolean> {
  try {
    const controller = new AbortController();
    const timeoutId = setTimeout(() => controller.abort(), 1200);
    const res = await fetch("http://127.0.0.1:8000/api/health", {
      signal: controller.signal,
      cache: "no-store",
    });
    clearTimeout(timeoutId);
    return res.ok;
  } catch {
    return false;
  }
}

function resolveRepoRoot(): string {
  const cwd = process.cwd();
  // Check if cwd is already the repo root
  if (fs.existsSync(path.join(cwd, "api", "main.py"))) {
    return cwd;
  }
  // Check parent directory
  const parent = path.resolve(cwd, "..");
  if (fs.existsSync(path.join(parent, "api", "main.py"))) {
    return parent;
  }
  // Hardcoded fallback for this project
  return "d:\\bau-research-engine";
}

function resolvePythonPath(repoRoot: string): string {
  const venvWindows = path.join(repoRoot, ".venv", "Scripts", "python.exe");
  if (fs.existsSync(venvWindows)) {
    return venvWindows;
  }
  const venvUnix = path.join(repoRoot, ".venv", "bin", "python");
  if (fs.existsSync(venvUnix)) {
    return venvUnix;
  }
  return "python";
}

export async function POST() {
  try {
    // 1. Check if backend is already alive
    const alreadyAlive = await isBackendRunning();
    if (alreadyAlive) {
      return NextResponse.json({
        success: true,
        message: "Backend server is already running on port 8000.",
        running: true,
      });
    }

    const repoRoot = resolveRepoRoot();
    const pythonPath = resolvePythonPath(repoRoot);

    // 2. Spawn detached Uvicorn process
    const child = spawn(
      pythonPath,
      ["-m", "uvicorn", "api.main:app", "--host", "127.0.0.1", "--port", "8000"],
      {
        cwd: repoRoot,
        detached: true,
        stdio: "ignore",
        windowsHide: true,
      }
    );

    child.unref();

    // 3. Poll until server is ready (up to 12 seconds)
    const startTime = Date.now();
    const maxWaitMs = 12000;
    const intervalMs = 400;

    while (Date.now() - startTime < maxWaitMs) {
      await new Promise((resolve) => setTimeout(resolve, intervalMs));
      const healthy = await isBackendRunning();
      if (healthy) {
        return NextResponse.json({
          success: true,
          message: "FastAPI backend server started successfully on port 8000!",
          running: true,
          elapsedMs: Date.now() - startTime,
        });
      }
    }

    return NextResponse.json(
      {
        success: false,
        message:
          "Server process was initiated, but port 8000 did not respond within 12 seconds. Please check database locks or backend logs.",
        running: false,
      },
      { status: 504 }
    );
  } catch (error: any) {
    return NextResponse.json(
      {
        success: false,
        message: error?.message || "Failed to start backend process.",
        running: false,
      },
      { status: 500 }
    );
  }
}
