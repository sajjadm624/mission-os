"use client";

import { useEffect, useState } from "react";

type HealthStatus = {
  status: string;
  version: string;
  services: Record<string, string>;
} | null;

export default function Home() {
  const [health, setHealth] = useState<HealthStatus>(null);
  const [error, setError] = useState<string | null>(null);

  useEffect(() => {
    fetch("/api/backend/health")
      .then((r) => r.json())
      .then(setHealth)
      .catch(() => setError("Backend unreachable"));
  }, []);

  return (
    <main className="min-h-screen flex items-center justify-center bg-zinc-950 text-zinc-100 p-8">
      <div className="max-w-md w-full space-y-6">
        <div>
          <h1 className="text-2xl font-bold tracking-tight">Mission OS</h1>
          <p className="text-zinc-400 text-sm mt-1">Operation Australia 2027</p>
        </div>

        <div className="rounded-lg border border-zinc-800 bg-zinc-900 p-4 space-y-2">
          <p className="text-xs font-mono text-zinc-500 uppercase tracking-wider">System Status</p>

          {error && (
            <div className="flex items-center gap-2 text-sm text-red-400">
              <span className="w-2 h-2 rounded-full bg-red-500 inline-block" />
              {error}
            </div>
          )}

          {health && (
            <>
              <div className="flex items-center gap-2 text-sm">
                <span
                  className={`w-2 h-2 rounded-full inline-block ${
                    health.status === "ok" ? "bg-green-500" : "bg-yellow-500"
                  }`}
                />
                <span className="text-zinc-300">
                  Backend <span className="text-zinc-500 font-mono">v{health.version}</span>
                </span>
              </div>
              {Object.entries(health.services).map(([name, status]) => (
                <div key={name} className="flex items-center gap-2 text-sm pl-4">
                  <span
                    className={`w-1.5 h-1.5 rounded-full inline-block ${
                      status === "ok" ? "bg-green-500" : "bg-red-500"
                    }`}
                  />
                  <span className="text-zinc-400 capitalize">{name}</span>
                  <span className="text-zinc-600 font-mono text-xs">{status}</span>
                </div>
              ))}
            </>
          )}

          {!health && !error && (
            <p className="text-sm text-zinc-500 animate-pulse">Connecting…</p>
          )}
        </div>

        <p className="text-xs text-zinc-600 text-center">
          Phase 0 — Foundation · Chat interface coming in Phase 1
        </p>
      </div>
    </main>
  );
}
