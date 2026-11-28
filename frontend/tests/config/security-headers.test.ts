import { describe, expect, it } from "vitest";

import { contentSecurityPolicy, securityHeaders } from "@/config/security-headers";

import nextConfig from "../../next.config";

const PRODUCTION_POLICY =
  "default-src 'self'; script-src 'self' 'unsafe-inline'; style-src 'self' 'unsafe-inline'; img-src 'self' data:; media-src 'self' blob:; connect-src 'self'; object-src 'none'; base-uri 'self'; form-action 'self'; frame-ancestors 'none'";

describe("contentSecurityPolicy", () => {
  it("allows only the app's own address, apart from inline scripts and styles", () => {
    expect(contentSecurityPolicy(false)).toBe(PRODUCTION_POLICY);
  });

  it("allows eval for scripts only in development", () => {
    expect(contentSecurityPolicy(true)).toContain("script-src 'self' 'unsafe-inline' 'unsafe-eval';");
    expect(contentSecurityPolicy(false)).not.toContain("unsafe-eval");
  });
});

describe("securityHeaders", () => {
  it("sets each header once", () => {
    const keys = securityHeaders(false).map((header) => header.key);

    expect(new Set(keys).size).toBe(keys.length);
  });

  it("sets the headers browsers check", () => {
    expect(Object.fromEntries(securityHeaders(false).map(({ key, value }) => [key, value]))).toEqual({
      "Content-Security-Policy": PRODUCTION_POLICY,
      "Permissions-Policy": "camera=(), microphone=(), geolocation=()",
      "Referrer-Policy": "same-origin",
      "X-Content-Type-Options": "nosniff",
      "X-Frame-Options": "DENY",
    });
  });

  it("leaves out Strict-Transport-Security, which belongs to the layer that ends TLS", () => {
    const keys = securityHeaders(false).map((header) => header.key);

    expect(keys).not.toContain("Strict-Transport-Security");
  });
});

describe("the Next.js config", () => {
  it("sends the headers on every path", async () => {
    const rules = await nextConfig.headers?.();

    expect(rules).toEqual([{ headers: securityHeaders(false), source: "/:path*" }]);
  });
});
