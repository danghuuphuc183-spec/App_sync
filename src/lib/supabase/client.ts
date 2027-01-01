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
  return process.env.NEXT_PUBLIC_SUPABASE_URL?.trim() || PILOT_SUPABASE_URL;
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
  return (
    process.env.NEXT_PUBLIC_SUPABASE_PUBLISHABLE_KEY?.trim() ||
    process.env.NEXT_PUBLIC_SUPABASE_ANON_KEY?.trim() ||
    PILOT_SUPABASE_PUBLISHABLE_KEY
  );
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
