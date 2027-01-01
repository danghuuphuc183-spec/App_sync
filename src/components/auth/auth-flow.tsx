"use client";

import * as React from "react";
import { useRouter } from "next/navigation";
import { ArrowLeft, Check, KeyRound, Loader2, MapPin, Shield, Smartphone, Sparkles, Users, Watch } from "lucide-react";
import { cn } from "@/lib/utils";
import { useAuth } from "@/context/auth-context";
import { formatVnPhone, normalizeVnPhone } from "@/features/auth/accounts";
import { pinProblemVi } from "@/features/auth/pilot-auth";
import { readOnboarding } from "@/features/onboarding/onboarding";
import { shouldPromptAfterLogin } from "@/features/verification/face-policy";
import { loadFaceRecord, loadLastLoginPrompt, saveLastLoginPrompt } from "@/features/verification/face-store";

type Step = "welcome" | "phone" | "pin";
type Mode = "login" | "register";

function GoogleIcon() {
  return (
    <svg viewBox="0 0 48 48" className="h-5 w-5" aria-hidden>
      <path fill="#FFC107" d="M43.6 20.5H42V20H24v8h11.3C33.7 32.6 29.2 36 24 36c-6.6 0-12-5.4-12-12s5.4-12 12-12c3.1 0 5.8 1.2 7.9 3.1l5.7-5.7C34 6.1 29.3 4 24 4 12.9 4 4 12.9 4 24s8.9 20 20 20 20-8.9 20-20c0-1.3-.1-2.4-.4-3.5z" />
      <path fill="#FF3D00" d="M6.3 14.7l6.6 4.8C14.7 15.1 19 12 24 12c3.1 0 5.8 1.2 7.9 3.1l5.7-5.7C34 6.1 29.3 4 24 4 16.3 4 9.7 8.3 6.3 14.7z" />
      <path fill="#4CAF50" d="M24 44c5.2 0 9.9-2 13.4-5.2l-6.2-5.2C29.2 35.1 26.7 36 24 36c-5.2 0-9.6-3.3-11.3-8l-6.5 5C9.5 39.6 16.2 44 24 44z" />
      <path fill="#1976D2" d="M43.6 20.5H42V20H24v8h11.3c-.8 2.2-2.2 4.2-4.1 5.6l6.2 5.2C37 38.2 44 33 44 24c0-1.3-.1-2.4-.4-3.5z" />
    </svg>
  );
}

const inputCls =
  "mt-1.5 w-full rounded-xl bg-white/[0.07] border border-white/15 px-4 h-12 text-[15px] font-semibold outline-none focus:border-brand-sky placeholder:text-white/30";

/**
 * Đăng nhập / Đăng ký (bản thử nghiệm):
 *  - Google: đăng nhập Google thật qua Supabase, mỗi Gmail là một tài khoản riêng.
 *  - Số điện thoại + mã PIN 6 số: chưa cần OTP/SMS trong giai đoạn thử nghiệm.
 * Tài khoản mới → khảo sát cá nhân hoá (/bat-dau). Tài khoản cũ → vào app.
 */
export function AuthFlow() {
  const router = useRouter();
  const { signInWithPhone, signUpWithPhone, loginWithGoogle } = useAuth();
  const [mode, setMode] = React.useState<Mode>("login");
  const [step, setStep] = React.useState<Step>("welcome");
  const [phoneInput, setPhoneInput] = React.useState("");
  const [name, setName] = React.useState("");
  const [pin, setPin] = React.useState("");
  const [pin2, setPin2] = React.useState("");
  const [busy, setBusy] = React.useState(false);
  const [error, setError] = React.useState("");
  const [welcome, setWelcome] = React.useState<string | null>(null);

  const phone = normalizeVnPhone(phoneInput);

  const goHome = (who: string) => {
    setWelcome(who);
    const gender = readOnboarding()?.gender ?? "unspecified";
    const prompt = shouldPromptAfterLogin({ gender }, loadFaceRecord(), loadLastLoginPrompt());
    if (prompt) saveLastLoginPrompt();
    setTimeout(() => router.push(prompt ? "/xac-minh-khuon-mat?next=/" : "/"), 700);
  };

  const google = async () => {
    setBusy(true);
    setError("");
    try {
      await loginWithGoogle(); // chuyển trang sang Google; quay lại /auth/callback
    } catch (e) {
      setError(e instanceof Error ? e.message : "Không mở được đăng nhập Google.");
      setBusy(false);
    }
  };

  const submitPin = async () => {
    if (!phone) return;
    setError("");
    if (mode === "register") {
      if (name.trim().length < 2) return setError("Tên hiển thị cần ít nhất 2 ký tự.");
      const problem = pinProblemVi(pin);
      if (problem) return setError(problem);
      if (pin !== pin2) return setError("Hai lần nhập mã PIN chưa khớp.");
    }
    setBusy(true);
    try {
      if (mode === "register") {
        await signUpWithPhone({ phone, pin, name });
        router.push("/bat-dau");
      } else {
        const { needsOnboarding } = await signInWithPhone(phone, pin);
        if (needsOnboarding) router.push("/bat-dau");
        else goHome("bạn");
      }
    } catch (e) {
      setError(e instanceof Error ? e.message : "Có lỗi xảy ra. Vui lòng thử lại.");
      setBusy(false);
    }
  };

  const back = () => {
    setError("");
    setStep(step === "pin" ? "phone" : "welcome");
  };

  return (
    <div className="relative min-h-dvh overflow-clip bg-[#020611] text-white">
      <div className="absolute inset-0 intro-grid opacity-60" />
      <div className="absolute -top-40 left-1/2 -translate-x-1/2 h-[520px] w-[520px] rounded-full bg-brand/30 blur-[120px]" />

      <div className="relative mx-auto flex min-h-dvh max-w-md flex-col px-6 pb-8 pt-[max(24px,env(safe-area-inset-top))]">
        {step !== "welcome" && (
          <button onClick={back} aria-label="Quay lại" className="h-10 w-10 -ml-2 rounded-full hover:bg-white/10 flex items-center justify-center transition-colors">
            <ArrowLeft className="h-5 w-5" />
          </button>
        )}

        {step === "welcome" && (
          <div className="flex flex-1 flex-col animate-in fade-in duration-500">
            <div className="flex flex-col items-center pt-8">
              <div className="relative welcome-float">
                <div className="absolute inset-0 rounded-3xl bg-brand-sky/40 blur-2xl" />
                <img src="/logo-icon-584.png" alt="SYNESIS" className="relative h-20 w-20 rounded-3xl shadow-xl" />
              </div>
              <p className="mt-3 text-[26px] font-black tracking-[0.14em] font-display">SYN≡SIS</p>
              <h1 className="mt-2 text-center text-[22px] font-extrabold leading-tight font-display">
                Tìm bạn tập hợp nhịp,
                <br />
                <span className="bg-gradient-to-r from-brand-sky to-white bg-clip-text text-transparent">giữ kỷ luật cùng nhau</span>
              </h1>
            </div>

            <ul className="mt-5 space-y-2">
              {([
                [MapPin, "Ghép bạn tập trong bán kính 3 km, trùng giờ rảnh"],
                [Users, "Hợp môn tập, cường độ, phong cách giao tiếp và vibe"],
                [Watch, "Đồng bộ Strava, Apple Health, Samsung Health, Hevy"],
                [Shield, "Điểm uy tín chống bùng kèo, tuỳ chọn chỉ ghép cùng giới"],
              ] as const).map(([I, text]) => (
                <li key={text} className="flex items-center gap-2.5 rounded-xl bg-white/[0.05] border border-white/10 px-3 py-2 backdrop-blur">
                  <span className="h-7 w-7 shrink-0 rounded-lg bg-brand/30 flex items-center justify-center">
                    <I className="h-3.5 w-3.5 text-brand-sky" />
                  </span>
                  <span className="text-[12.5px] text-white/90">{text}</span>
                </li>
              ))}
            </ul>

            <div className="mt-6">
              <ModeTabs mode={mode} onChange={(m) => { setMode(m); setError(""); }} />
            </div>
            <div className="mt-4 space-y-2.5">
              <p className="text-center text-[12.5px] text-white/70">
                {mode === "login" ? "Chào mừng trở lại! Chọn cách bạn đã dùng để đăng ký." : "Tạo tài khoản mới, sau đó trả lời khảo sát ~2 phút để ghép bạn tập."}
              </p>
              <button
                onClick={() => void google()}
                disabled={busy}
                className="w-full h-11 rounded-lg bg-white text-black font-bold text-[14.5px] flex items-center justify-center gap-2.5 hover:bg-neutral-100 active:scale-[0.98] transition-all disabled:opacity-70"
              >
                {busy ? <Loader2 className="h-4 w-4 animate-spin" /> : <GoogleIcon />} {mode === "login" ? "Đăng nhập với Google" : "Đăng ký với Google"}
              </button>
              <button
                onClick={() => setStep("phone")}
                className="w-full h-11 rounded-lg bg-brand text-white font-bold text-[14.5px] flex items-center justify-center gap-2.5 hover:bg-brand-500 active:scale-[0.98] transition-all shadow-lg shadow-brand/30"
              >
                <Smartphone className="h-4 w-4" /> {mode === "login" ? "Đăng nhập bằng số điện thoại" : "Đăng ký bằng số điện thoại"}
              </button>
              <p className="pt-1 text-center text-[11.5px] text-white/55">
                {mode === "login"
                  ? "Chưa có tài khoản? Chọn tab “Đăng ký” ở trên."
                  : "Với Google, tài khoản được tạo ngay lần đăng nhập đầu tiên. Bản thử nghiệm: đăng ký số điện thoại chưa cần mã OTP."}
              </p>
              <p className="text-center text-[10.5px] text-white/40">
                Tiếp tục nghĩa là bạn đồng ý{" "}
                <a href="/dieu-khoan" className="underline">Điều khoản sử dụng</a> và{" "}
                <a href="/quyen-rieng-tu" className="underline">Chính sách quyền riêng tư</a> của SYNESIS.
              </p>
            </div>
            {error && <p role="alert" className="mt-3 text-center text-[12px] text-red-300">{error}</p>}
          </div>
        )}

        {step === "phone" && (
          <form
            onSubmit={(e) => { e.preventDefault(); if (phone) { setError(""); setStep("pin"); } }}
            className="flex flex-1 flex-col pt-4 animate-in fade-in slide-in-from-right-4 duration-300"
          >
            <ModeTabs mode={mode} onChange={(m) => { setMode(m); setError(""); }} />
            <h1 className="mt-4 text-[24px] font-extrabold font-display">{mode === "login" ? "Đăng nhập" : "Tạo tài khoản mới"}</h1>
            <p className="mt-1 text-[13px] text-white/60">Nhập số điện thoại của bạn. Mỗi số là một tài khoản riêng.</p>
            <label className="mt-5 block">
              <span className="text-[12px] font-semibold text-white/70">Số điện thoại</span>
              <div className="mt-1.5 flex items-center rounded-xl bg-white/[0.07] border border-white/15 focus-within:border-brand-sky">
                <span className="pl-4 pr-2 text-[15px] font-semibold text-white/60">+84</span>
                <input
                  autoFocus
                  inputMode="tel"
                  autoComplete="tel-national"
                  aria-label="Số điện thoại"
                  value={phoneInput}
                  onChange={(e) => setPhoneInput(e.target.value)}
                  placeholder="0912 345 678"
                  className="h-12 flex-1 bg-transparent pr-4 text-[16px] font-semibold outline-none placeholder:text-white/30"
                />
              </div>
            </label>
            {phoneInput && !phone && <p className="mt-2 text-[12px] text-amber-300">Số di động Việt Nam gồm 10 số, bắt đầu bằng 03, 05, 07, 08 hoặc 09.</p>}
            <button type="submit" disabled={!phone} className="mt-auto h-12 rounded-xl bg-brand font-bold text-[15px] disabled:opacity-40">
              Tiếp tục
            </button>
          </form>
        )}

        {step === "pin" && phone && (
          <form onSubmit={(e) => { e.preventDefault(); void submitPin(); }} className="flex flex-1 flex-col pt-4 animate-in fade-in slide-in-from-right-4 duration-300">
            <ModeTabs mode={mode} onChange={(m) => { setMode(m); setError(""); setPin(""); setPin2(""); }} />
            <h1 className="mt-4 text-[24px] font-extrabold font-display">{mode === "login" ? "Nhập mã PIN" : "Đặt tên và mã PIN"}</h1>
            <p className="mt-1 text-[13px] text-white/60">
              Số điện thoại: <b className="text-white">{formatVnPhone(phone)}</b>
            </p>
            <div className="mt-5 space-y-3">
              {mode === "register" && (
                <label className="block">
                  <span className="text-[12px] font-semibold text-white/70">Tên hiển thị</span>
                  <input autoFocus value={name} onChange={(e) => setName(e.target.value)} placeholder="VD: Nguyễn Văn A" maxLength={40} className={inputCls} />
                </label>
              )}
              <label className="block">
                <span className="text-[12px] font-semibold text-white/70">{mode === "login" ? "Mã PIN (6 số)" : "Tạo mã PIN 6 số"}</span>
                <input
                  autoFocus={mode === "login"}
                  type="password"
                  inputMode="numeric"
                  autoComplete={mode === "login" ? "current-password" : "new-password"}
                  aria-label={mode === "login" ? "Mã PIN" : "Tạo mã PIN"}
                  value={pin}
                  onChange={(e) => setPin(e.target.value.replace(/\D/g, "").slice(0, 6))}
                  placeholder="••••••"
                  className={cn(inputCls, "tracking-[0.5em]")}
                />
              </label>
              {mode === "register" && (
                <label className="block">
                  <span className="text-[12px] font-semibold text-white/70">Nhập lại mã PIN</span>
                  <input
                    type="password"
                    inputMode="numeric"
                    autoComplete="new-password"
                    aria-label="Nhập lại mã PIN"
                    value={pin2}
                    onChange={(e) => setPin2(e.target.value.replace(/\D/g, "").slice(0, 6))}
                    placeholder="••••••"
                    className={cn(inputCls, "tracking-[0.5em]")}
                  />
                </label>
              )}
            </div>
            <div className="mt-4 flex items-start gap-2 rounded-xl bg-white/[0.05] border border-white/10 p-3 text-[12px] text-white/70">
              <KeyRound className="mt-0.5 h-4 w-4 shrink-0 text-brand-sky" />
              <span>
                {mode === "login"
                  ? "Quên mã PIN? Bản thử nghiệm chưa có đặt lại tự động, hãy nhắn quản trị viên."
                  : "Dùng mã PIN này để đăng nhập trên máy khác. Không dùng 123456 hay 6 số giống nhau."}
              </span>
            </div>
            {error && <p role="alert" className="mt-3 text-[12.5px] text-red-300">{error}</p>}
            <button
              type="submit"
              disabled={busy || pin.length !== 6 || (mode === "register" && (pin2.length !== 6 || name.trim().length < 2))}
              className="mt-auto h-12 rounded-xl bg-brand font-bold text-[15px] flex items-center justify-center gap-2 disabled:opacity-40"
            >
              {busy && <Loader2 className="h-4 w-4 animate-spin" />}
              {mode === "login" ? "Đăng nhập" : "Tạo tài khoản"}
            </button>
          </form>
        )}
      </div>

      {welcome && (
        <div className="fixed inset-0 z-[1300] flex items-center justify-center bg-[#020611]/90 backdrop-blur animate-in fade-in">
          <div className="text-center">
            <div className="mx-auto h-14 w-14 rounded-full bg-white/10 flex items-center justify-center">
              <Check className="h-7 w-7 text-white" />
            </div>
            <p className="mt-3 text-[20px] font-extrabold font-display">Chào mừng trở lại, {welcome}!</p>
          </div>
        </div>
      )}
    </div>
  );
}

function ModeTabs({ mode, onChange }: { mode: Mode; onChange: (m: Mode) => void }) {
  return (
    <div className="p-1 rounded-xl bg-white/[0.08] border border-white/10 flex items-center gap-1" role="tablist">
      {(["login", "register"] as const).map((m) => (
        <button
          key={m}
          type="button"
          role="tab"
          aria-selected={mode === m}
          onClick={() => onChange(m)}
          className={cn("flex-1 py-2 rounded-lg text-[13px] font-bold transition-all", mode === m ? "bg-brand text-white shadow-md" : "text-white/60 hover:text-white")}
        >
          {m === "login" ? "Đăng nhập" : "Đăng ký"}
        </button>
      ))}
    </div>
  );
}
