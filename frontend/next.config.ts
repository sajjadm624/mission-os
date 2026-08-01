import type { NextConfig } from "next";

const nextConfig: NextConfig = {
  // API requests to /api/backend/* are proxied to the FastAPI backend
  async rewrites() {
    return [
      {
        source: "/api/backend/:path*",
        // BACKEND_URL is container-to-container; falls back to localhost for local dev outside Docker
        destination: `${process.env.BACKEND_URL ?? "http://localhost:8000"}/api/v1/:path*`,
      },
    ];
  },
};

export default nextConfig;
