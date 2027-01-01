import * as React from "react";
import Link from "next/link";

export function LegalPage({ title, updated, children }: { title: string; updated: string; children: React.ReactNode }) {
  return (
    <main className="min-h-dvh bg-[#020611] text-white">
      <article className="mx-auto max-w-2xl px-5 py-8 text-[14px] leading-relaxed text-white/85 [&_h2]:mt-6 [&_h2]:mb-2 [&_h2]:text-[16px] [&_h2]:font-extrabold [&_h2]:text-white [&_li]:ml-5 [&_li]:list-disc [&_p]:mb-2">
        <Link href="/dang-nhap" className="text-[13px] text-brand-sky underline">← Quay lại đăng nhập</Link>
        <h1 className="mt-4 text-[24px] font-extrabold font-display text-white">{title}</h1>
        <p className="mb-5 text-[12px] text-white/50">Cập nhật: {updated} · Bản thử nghiệm (pilot)</p>
        {children}
      </article>
    </main>
  );
}
