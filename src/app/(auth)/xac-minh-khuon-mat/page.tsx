"use client";

import * as React from "react";
import { useRouter } from "next/navigation";
import { ArrowLeft } from "lucide-react";
import { FaceVerificationFlow } from "@/components/verification/face-verification-flow";
import { readOnboarding } from "@/features/onboarding/onboarding";

/** Xác minh khuôn mặt cho tài khoản đã có (đăng nhập lại) hoặc khi bị yêu cầu trước kèo chỉ nữ / Host nữ */
export default function FaceVerificationPage() {
  const router = useRouter();
  const [birthYear, setBirthYear] = React.useState<number | null>(null);
  React.useEffect(() => {
    setBirthYear(readOnboarding()?.birthYear ?? null);
  }, []);
  const back = () => {
    const next = new URLSearchParams(window.location.search).get("next");
    router.replace(next && next.startsWith("/") && !next.startsWith("//") ? next : "/ho-so");
  };
  return (
    <main className="min-h-dvh bg-[#020611] text-white">
      <div className="mx-auto max-w-md px-5 pb-8 pt-[max(16px,env(safe-area-inset-top))]">
        <button onClick={back} aria-label="Quay lại" className="-ml-2 h-10 w-10 rounded-full hover:bg-white/10 flex items-center justify-center">
          <ArrowLeft className="h-5 w-5" />
        </button>
        <h1 className="mt-3 text-[25px] font-extrabold font-display">Xác minh khuôn mặt</h1>
        <p className="mt-1 mb-5 text-[13.5px] text-white/60">Giữ an toàn cho các buổi tập gặp mặt ngoài đời.</p>
        <FaceVerificationFlow birthYear={birthYear} allowSkip onDone={back} />
      </div>
    </main>
  );
}
