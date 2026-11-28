import type { NextConfig } from "next";

import { z } from "zod";

import { API_BASE_PATH } from "./src/config/paths";
import { securityHeaders } from "./src/config/security-headers";

const DEFAULT_API_URL = "http://localhost:8000";

/** Outside `next dev` the reverse proxy in front of the app sends `/api` to the API. */
const nextConfig: NextConfig = {
  headers() {
    return [{ headers: securityHeaders(process.env.NODE_ENV === "development"), source: "/:path*" }];
  },
  images: { maximumDiskCacheSize: 0, unoptimized: true },
  output: "standalone",
  reactCompiler: true,
  rewrites() {
    if (process.env.NODE_ENV !== "development") {
      return [];
    }

    const apiUrl = z.url().parse(process.env.API_URL ?? DEFAULT_API_URL);

    return [{ destination: `${apiUrl}/:path*`, source: `${API_BASE_PATH}/:path*` }];
  },
  typedRoutes: true,
};

export default nextConfig;
