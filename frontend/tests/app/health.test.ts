import { describe, expect, it, vi } from "vitest";

import { GET } from "@/app/health/route";

describe("GET /health", () => {
  it("answers ok", async () => {
    const response = GET();

    expect(response.status).toBe(200);
    await expect(response.json()).resolves.toEqual({ status: "ok" });
  });

  it("does not call the API", () => {
    const fetchSpy = vi.spyOn(globalThis, "fetch");

    GET();

    expect(fetchSpy).not.toHaveBeenCalled();
    fetchSpy.mockRestore();
  });
});
