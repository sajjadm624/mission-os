import { NextRequest } from "next/server";

// Next.js rewrites() buffer responses — use a Route Handler to properly pipe SSE
export async function POST(req: NextRequest) {
  const body = await req.json();

  const backendUrl = process.env.BACKEND_URL ?? "http://localhost:8000";
  const upstream = await fetch(`${backendUrl}/api/v1/chat/stream`, {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify(body),
  });

  // Pipe the ReadableStream directly — no buffering
  return new Response(upstream.body, {
    status: upstream.status,
    headers: {
      "Content-Type": "text/event-stream",
      "Cache-Control": "no-cache",
      "X-Accel-Buffering": "no",
    },
  });
}
