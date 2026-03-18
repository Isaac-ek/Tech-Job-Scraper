import type { NextConfig } from "next";

const nextConfig: NextConfig = {
  /* config options here */
  experimental: {
    // Allow accessing the dev server from your LAN IP (e.g. 192.168.x.x)
    allowedDevOrigins: ["http://192.168.0.178:3000"],
  },
};

export default nextConfig;
