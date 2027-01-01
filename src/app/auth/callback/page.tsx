"use client";

import * as React from "react";
import { useRouter } from "next/navigation";
import { Loader2 } from "lucide-react";
import { getSupabaseBrowserClient } from "@/lib/supabase/client";
import { signUpErrorVi } from "@/features/auth/pilot-auth";
import { readOnboarding } from "@/features/onboarding/onboarding";
import { shouldPromptAfterLogin } from "@/features/verification/face-policy";
import { loadFaceRecord, loadLastLoginPrompt, saveLastLoginPrompt } from "@/features/verification/face-store";

/** Google quay về đây: đổi mã lấy phiên, rồi vào app (tài khoản cũ) hoặc khảo sát cá nhân hoá (tài khoản mới) */
export default function AuthCallbackPage() {
  const router = useRouter();
  const [error, setError] = React.useState("");

  React.useEffect(() => {
    let active = true;
    const finish = async () => {
      const supabase = getSupabaseBrowserClient();
      const hash = new URLSearchParams(window.location.hash.replace(/^#/, ""));
      const query = new URLSearchParams(window.location.search);
      const errorDescription = query.get("error_description") || hash.get("error_description");
      if (errorDescription) throw new Error(signUpErrorVi(errorDescription));

      const code = query.get("code");
      if (code) {
        const { error: exchangeError } = await supabase.auth.exchangeCodeForSession(code);
        if (exchangeError) throw new Error(`Không hoàn tất được đăng nhập Google: ${exchangeError.message}`);
      }
      const { data: { session } } = await supabase.auth.getSession();
      const authUser = session?.user;
      if (!authUser) throw new Error("Không nhận được phiên đăng nhập Google. Vui lòng thử lại.");

      const { data: profile } = await supabase.from("synesis_profiles").select("onboarding_completed").eq("id", authUser.id).maybeSingle();
      if (!profile) {
        const meta = authUser.user_metadata || {};
        const name = String(meta.full_name || meta.name || authUser.email?.split("@")[0] || "Vận động viên").trim().slice(0, 40);
        const { error: insertError } = await supabase.from("synesis_profiles").upsert({
          id: authUser.id,
          display_name: name.length >= 2 ? name : "Vận động viên",
          email: authUser.email?.toLowerCase() ?? null,
          phone: null,
          auth_provider: "google",
          name_completed: true,
          onboarding_completed: false,
        }, { onConflict: "id", ignoreDuplicates: true });
        if (insertError) throw new Error(signUpErrorVi(insertError.message));
      }
      if (!active) return;
      // Tài khoản mới: khảo sát /bat-dau (có bước xác minh khuôn mặt ngay sau "Giới thiệu về bạn").
      if (!profile?.onboarding_completed) return router.replace("/bat-dau");
      // Tài khoản cũ: như đăng nhập bằng SĐT, tài khoản nữ chưa xác minh được nhắc (tối đa 1 lần / 30 ngày).
      const gender = readOnboarding()?.gender ?? "unspecified";
      const prompt = shouldPromptAfterLogin({ gender }, loadFaceRecord(), loadLastLoginPrompt());
      if (prompt) saveLastLoginPrompt();
      router.replace(prompt ? "/xac-minh-khuon-mat?next=/" : "/");
    };
    void finish().catch((cause: unknown) => {
      if (active) setError(cause instanceof Error ? cause.message : "Không thể hoàn tất đăng nhập Google.");
    });
    return () => { active = false; };
  }, [router]);

  return <main className="grid min-h-dvh place-items-center bg-[#020611] px-6 text-white">
    <div className="text-center">
      {error ? <><p role="alert" className="text-red-300">{error}</p><button onClick={() => router.replace("/dang-nhap")} className="mt-4 rounded-xl bg-white/10 px-4 py-2">Quay lại đăng nhập</button></> : <><Loader2 className="mx-auto h-8 w-8 animate-spin" /><p className="mt-3">Đang xác minh tài khoản Google…</p></>}
    </div>
  </main>;
}
