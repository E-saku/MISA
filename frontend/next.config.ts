import type { NextConfig } from "next";

const nextConfig: NextConfig = {
  // Dockerの本番ビルドに必要（standalone モード）
  output: "standalone",
  async rewrites() {
    return [
      {
        source: "/api/v1/:path*",
        destination: `${process.env.NEXT_PUBLIC_API_URL || "http://localhost:8000"}/api/v1/:path*`,
      },
    ];
  },
};

export default nextConfig;
