import { createClient, type SupabaseClient } from "@supabase/supabase-js";

let browserClient: SupabaseClient | null = null;

/**
 * Project Supabase của bản thử nghiệm SYNESIS. Đây là URL và khoá CÔNG KHAI (publishable),
 * được thiết kế để nằm trong mã web; quyền truy cập dữ liệu do RLS trên database kiểm soát.
 * Biến môi trường NEXT_PUBLIC_SUPABASE_* (nếu có) luôn được ưu tiên.
 * Đặt NEXT_PUBLIC_SUPABASE_DISABLED=true để chạy hoàn toàn trên máy (không gọi Supabase).
 */
const PILOT_SUPABASE_URL = "https://uubnsfmahhdiemhcaisn.supabase.co";
const PILOT_SUPABASE_PUBLISHABLE_KEY = "sb_publishable_8iL0kMYl0ZR3gS9lHvGQuA_kJrqEmpa";
const supabaseDisabled = () => process.env.NEXT_PUBLIC_SUPABASE_DISABLED === "true";

function getPublicSupabaseUrl() {
  if (supabaseDisabled()) return undefined;
  const fromEnv = process.env.NEXT_PUBLIC_SUPABASE_URL?.trim();
  // Bỏ qua giá trị đặt nhầm trên máy chủ (vd "true", "replace-with-…") và dùng project thử nghiệm
  return fromEnv && /^https?:\/\/[^\s]+\.[^\s]+/i.test(fromEnv) && !/your-project-ref/i.test(fromEnv) ? fromEnv : PILOT_SUPABASE_URL;
}

/** Khoá công khai hợp lệ: sb_publishable_… hoặc JWT anon (eyJ…) */
function looksLikePublicKey(k?: string) {
  return !!k && /^(sb_publishable_[A-Za-z0-9_-]{10,}|eyJ[A-Za-z0-9_-]+\.[A-Za-z0-9_-]+\.[A-Za-z0-9_-]+)$/.test(k);
}

export interface SupabaseConfig {
  url: string;
  anonKey: string;
  isMock: boolean;
}

export function getSupabaseConfig(): SupabaseConfig {
  const url = getPublicSupabaseUrl() || "http://127.0.0.1:54321";
  const anonKey = getPublicSupabaseKey() || "dummy_key";
  return {
    url,
    anonKey,
    isMock: process.env.NEXT_PUBLIC_ENABLE_MOCK_PROVIDER === "true" || anonKey.includes("dummy") || !url.startsWith("http"),
  };
}

export function isSupabaseConfigured() {
  if (process.env.NODE_ENV === "test") return false;
  const url = getPublicSupabaseUrl();
  const anonKey = getPublicSupabaseKey();
  return Boolean(
    url &&
    anonKey &&
    /^https?:\/\//i.test(url) &&
    !/dummy|replace[-_ ]?with|your[-_ ]?(supabase|anon)/i.test(anonKey),
  );
}

function getPublicSupabaseKey() {
  if (supabaseDisabled()) return undefined;
  const url = getPublicSupabaseUrl();
  const candidates = [process.env.NEXT_PUBLIC_SUPABASE_PUBLISHABLE_KEY?.trim(), process.env.NEXT_PUBLIC_SUPABASE_ANON_KEY?.trim()];
  const fromEnv = candidates.find(looksLikePublicKey);
  // Khoá trong biến môi trường chỉ dùng khi URL cũng lấy từ biến môi trường (tránh ghép khoá project A với URL project B)
  if (fromEnv && url !== PILOT_SUPABASE_URL) return fromEnv;
  return url === PILOT_SUPABASE_URL ? (fromEnv && process.env.NEXT_PUBLIC_SUPABASE_URL?.trim() === PILOT_SUPABASE_URL ? fromEnv : PILOT_SUPABASE_PUBLISHABLE_KEY) : fromEnv;
}

/**
 * Máy chủ có cho đăng ký ngay (không cần xác nhận email) không?
 * Đăng ký SĐT + PIN dùng email nội bộ không có hộp thư thật, nên phải tắt "Confirm email".
 * Kiểm tra trước để không gửi email xác nhận tới địa chỉ không tồn tại.
 */
export async function canSignUpWithoutEmailConfirm(): Promise<boolean> {
  const url = getPublicSupabaseUrl();
  const key = getPublicSupabaseKey();
  if (!url || !key) return false;
  try {
    const res = await fetch(`${url.replace(/\/$/, "")}/auth/v1/settings`, { headers: { apikey: key }, cache: "no-store" });
    if (!res.ok) return false;
    const settings = (await res.json()) as { mailer_autoconfirm?: boolean; disable_signup?: boolean };
    return settings.mailer_autoconfirm === true && settings.disable_signup !== true;
  } catch {
    return false;
  }
}

export function getSupabaseBrowserClient() {
  if (!isSupabaseConfigured()) {
    throw new Error("Ứng dụng chưa được cấu hình Supabase. Vui lòng thử lại sau.");
  }
  if (!browserClient) {
    browserClient = createClient(
      getPublicSupabaseUrl()!,
      getPublicSupabaseKey()!,
      {
        auth: {
          autoRefreshToken: true,
          detectSessionInUrl: false,
          flowType: "pkce",
          persistSession: true,
        },
      },
    );
  }
  return browserClient;
}
