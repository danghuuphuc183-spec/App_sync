import { afterEach, describe, expect, it, vi } from "vitest";

const load = async (env: Record<string, string | undefined>) => {
  vi.resetModules();
  vi.stubEnv("NODE_ENV", "production");
  for (const [k, v] of Object.entries(env)) vi.stubEnv(k, v as string);
  return import("./client");
};

describe("cấu hình Supabase bản thử nghiệm", () => {
  afterEach(() => vi.unstubAllEnvs());

  it("biến môi trường đặt nhầm (vd \"true\") vẫn dùng project thử nghiệm", async () => {
    const c = await load({ NEXT_PUBLIC_SUPABASE_URL: "true", NEXT_PUBLIC_SUPABASE_PUBLISHABLE_KEY: "" });
    expect(c.isSupabaseConfigured()).toBe(true);
    expect(c.getSupabaseConfig().url).toBe("https://uubnsfmahhdiemhcaisn.supabase.co");
  });

  it("không có biến môi trường: dùng project thử nghiệm", async () => {
    const c = await load({ NEXT_PUBLIC_SUPABASE_URL: "", NEXT_PUBLIC_SUPABASE_PUBLISHABLE_KEY: "" });
    expect(c.isSupabaseConfigured()).toBe(true);
  });

  it("có thể tắt hẳn Supabase để chạy trên máy", async () => {
    const c = await load({ NEXT_PUBLIC_SUPABASE_DISABLED: "true" });
    expect(c.isSupabaseConfigured()).toBe(false);
  });
});
