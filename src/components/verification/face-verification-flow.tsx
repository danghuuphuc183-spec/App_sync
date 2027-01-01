"use client";

import * as React from "react";
import { Camera, CameraOff, Check, Loader2, ShieldCheck, ScanFace, X } from "lucide-react";
import { cn } from "@/lib/utils";
import {
  DATA_SUBJECT_RIGHTS,
  FACE_BENEFITS,
  FACE_CONSENT_VERSION,
  FACE_GUARANTEES,
  FACE_PURPOSE,
  canStartVerification,
  giveConsent,
  isVerificationValid,
  recordAttempt,
  withdrawConsent,
  type FaceVerificationRecord,
} from "@/features/verification/face-policy";
import {
  CHALLENGE_TEXT,
  LIVENESS,
  evaluateSession,
  pickChallenges,
  toGray,
  type Challenge,
  type ChallengeCapture,
  type GrayFrame,
} from "@/features/verification/liveness";
import { loadFaceRecord, onDeviceDemoProvider, saveFaceRecord, type FaceVerificationProvider } from "@/features/verification/face-store";

type Stage = "intro" | "consent" | "camera" | "running" | "verified" | "failed" | "denied" | "blocked";

const HOLD_MS = 1200;
const ACTION_MS = 2200;
const FRAME_MS = 120;

const wait = (ms: number) => new Promise((r) => setTimeout(r, ms));

function cameraErrorText(e: unknown): string {
  const name = (e as { name?: string })?.name ?? "";
  if (name === "NotAllowedError" || name === "SecurityError")
    return "Bạn đã từ chối quyền máy ảnh. Mở Cài đặt trình duyệt → Quyền của trang → Máy ảnh → Cho phép, rồi thử lại.";
  if (name === "NotFoundError" || name === "OverconstrainedError") return "Không tìm thấy camera trước trên thiết bị này.";
  if (name === "NotSupportedError") return "Trình duyệt này không hỗ trợ camera. Hãy mở bằng Chrome hoặc Safari mới nhất.";
  if (name === "NotReadableError") return "Camera đang được ứng dụng khác sử dụng. Hãy đóng ứng dụng đó rồi thử lại.";
  return "Không mở được camera. Hãy thử lại hoặc dùng trình duyệt khác.";
}

export interface FaceVerificationFlowProps {
  birthYear?: number | null;
  /** Cho phép bỏ qua (không bắt buộc ở bước đăng nhập) */
  allowSkip?: boolean;
  onDone?: (outcome: "verified" | "skipped") => void;
  provider?: FaceVerificationProvider;
  className?: string;
}

export function FaceVerificationFlow({ birthYear, allowSkip = true, onDone, provider = onDeviceDemoProvider, className }: FaceVerificationFlowProps) {
  const [record, setRecord] = React.useState<FaceVerificationRecord>(() => loadFaceRecord());
  const [stage, setStage] = React.useState<Stage>(() => (isVerificationValid(loadFaceRecord()) ? "verified" : "intro"));
  const [agree, setAgree] = React.useState(false);
  const [message, setMessage] = React.useState("");
  const [prompt, setPrompt] = React.useState("");
  const [progress, setProgress] = React.useState(0);
  const videoRef = React.useRef<HTMLVideoElement>(null);
  const streamRef = React.useRef<MediaStream | null>(null);
  const cancelled = React.useRef(false);

  const persist = (r: FaceVerificationRecord) => {
    setRecord(r);
    saveFaceRecord(r);
  };

  const stopCamera = React.useCallback(() => {
    streamRef.current?.getTracks().forEach((t) => t.stop());
    streamRef.current = null;
    if (videoRef.current) videoRef.current.srcObject = null;
  }, []);

  React.useEffect(() => {
    cancelled.current = false;
    return () => {
      cancelled.current = true;
      stopCamera();
    };
  }, [stopCamera]);

  const gate = canStartVerification(record, { birthYear });

  const acceptConsent = () => {
    if (!agree) return;
    persist(giveConsent(record));
    setStage("camera");
  };

  /** Xin quyền máy ảnh — trình duyệt hiện hộp thoại hỏi người dùng */
  const requestCamera = async () => {
    setMessage("");
    if (typeof window !== "undefined" && !window.isSecureContext) {
      setMessage("Camera chỉ hoạt động trên kết nối bảo mật (https).");
      setStage("denied");
      return;
    }
    if (!navigator.mediaDevices?.getUserMedia) {
      setMessage("Trình duyệt này không hỗ trợ camera.");
      setStage("denied");
      return;
    }
    try {
      const stream = await navigator.mediaDevices.getUserMedia({
        video: { facingMode: "user", width: { ideal: 640 }, height: { ideal: 480 } },
        audio: false,
      });
      if (cancelled.current) {
        stream.getTracks().forEach((t) => t.stop());
        return;
      }
      streamRef.current = stream;
      setStage("running");
      // chờ thẻ video gắn vào DOM
      await wait(50);
      const v = videoRef.current;
      if (!v) throw new Error("no video element");
      v.srcObject = stream;
      await v.play().catch(() => undefined);
      await runChallenges();
    } catch (e) {
      console.warn("[face-verification] camera error:", (e as { name?: string })?.name, (e as Error)?.message);
      stopCamera();
      setMessage(cameraErrorText(e));
      setStage("denied");
    }
  };

  const grab = (ctx: CanvasRenderingContext2D): GrayFrame | null => {
    const v = videoRef.current;
    if (!v || v.readyState < 2) return null;
    const { FRAME_W: w, FRAME_H: h } = LIVENESS;
    ctx.save();
    ctx.translate(w, 0);
    ctx.scale(-1, 1); // lật gương giống màn hình selfie
    ctx.drawImage(v, 0, 0, w, h);
    ctx.restore();
    return toGray(ctx.getImageData(0, 0, w, h).data, w, h);
  };

  const collect = async (ctx: CanvasRenderingContext2D, durationMs: number, onTick: (f: number) => void) => {
    const frames: GrayFrame[] = [];
    const t0 = Date.now();
    while (Date.now() - t0 < durationMs && !cancelled.current) {
      const f = grab(ctx);
      if (f) frames.push(f);
      onTick((Date.now() - t0) / durationMs);
      await wait(FRAME_MS);
    }
    return frames;
  };

  const runChallenges = async () => {
    const canvas = document.createElement("canvas");
    canvas.width = LIVENESS.FRAME_W;
    canvas.height = LIVENESS.FRAME_H;
    const ctx = canvas.getContext("2d", { willReadFrequently: true });
    if (!ctx) throw new Error("no canvas");
    const challenges: Challenge[] = pickChallenges();
    let caps: ChallengeCapture[] = [];
    for (let i = 0; i < challenges.length; i++) {
      const c = challenges[i]!;
      setPrompt("Nhìn thẳng vào camera, giữ yên");
      const hold = await collect(ctx, HOLD_MS, (p) => setProgress((i + p * 0.4) / challenges.length));
      setPrompt(CHALLENGE_TEXT[c]);
      const action = await collect(ctx, ACTION_MS, (p) => setProgress((i + 0.4 + p * 0.6) / challenges.length));
      caps.push({ challenge: c, hold, action, mirrored: true });
      if (cancelled.current) return;
    }
    stopCamera();
    setPrompt("Đang kiểm tra…");
    const liveness = evaluateSession(caps);
    caps = []; // xoá khung hình khỏi bộ nhớ ngay sau khi xét (lưu 0 giây)
    const result = await provider.verify(liveness);
    const next = recordAttempt(loadFaceRecord().consent ? loadFaceRecord() : giveConsent(record), result.passed, provider.id);
    persist(next);
    setProgress(1);
    if (result.passed) {
      setStage("verified");
      onDone?.("verified");
    } else {
      setMessage(result.reasonVi || "Chưa xác minh được. Hãy thử lại ở nơi đủ sáng.");
      setStage(canStartVerification(next, { birthYear }).ok ? "failed" : "blocked");
    }
  };

  const withdraw = () => {
    stopCamera();
    persist(withdrawConsent(record));
    setAgree(false);
    setStage("intro");
  };

  const skip = () => {
    stopCamera();
    onDone?.("skipped");
  };

  const card = "rounded-2xl bg-white/[0.06] border border-white/10 p-3.5";

  if (!gate.ok && stage !== "verified") {
    return (
      <div className={cn(card, "text-[13.5px]", className)} role="alert" data-testid="face-blocked">
        {gate.reasonVi}
        {allowSkip && <SkipButton onClick={skip} />}
      </div>
    );
  }

  return (
    <div className={cn("space-y-3 text-white", className)} data-testid="face-verification" data-stage={stage}>
      {stage === "intro" && (
        <>
          <div className={cn(card, "flex gap-3")}>
            <ScanFace className="h-6 w-6 shrink-0 text-brand-sky" />
            <p className="text-[13.5px] text-white/85">{FACE_PURPOSE}</p>
          </div>
          <Section title="Quyền lợi khi xác minh" items={FACE_BENEFITS} icon="check" />
          <Section title="Synesis cam kết" items={FACE_GUARANTEES} icon="shield" />
          <p className="text-[12px] text-white/55">
            Chỉ bắt buộc khi bạn muốn: làm Host kèo (tài khoản nữ), tạo hoặc tham gia kèo chỉ nữ, làm Pacer đại sứ. Mất khoảng 15 giây.
          </p>
          <PrimaryButton onClick={() => setStage("consent")}>Bắt đầu xác minh</PrimaryButton>
          {allowSkip && <SkipButton onClick={skip} />}
        </>
      )}

      {stage === "consent" && (
        <>
          <div className={card}>
            <p className="text-[14px] font-bold">Đồng ý xử lý dữ liệu sinh trắc học</p>
            <dl className="mt-2 space-y-1.5 text-[12.5px] text-white/75">
              <div><dt className="inline font-semibold text-white/90">Mục đích: </dt><dd className="inline">xác nhận người thật, khớp tài khoản, để giữ an toàn khi gặp mặt tập luyện.</dd></div>
              <div><dt className="inline font-semibold text-white/90">Dữ liệu: </dt><dd className="inline">video khuôn mặt ngắn, xử lý ngay trên điện thoại.</dd></div>
              <div><dt className="inline font-semibold text-white/90">Thời gian lưu video: </dt><dd className="inline">0 giây — xoá ngay sau khi xét, không tải lên máy chủ.</dd></div>
              <div><dt className="inline font-semibold text-white/90">Được lưu: </dt><dd className="inline">kết quả đạt/không đạt, thời điểm, phiên bản văn bản ({FACE_CONSENT_VERSION}); hiệu lực 12 tháng.</dd></div>
              <div><dt className="inline font-semibold text-white/90">Căn cứ: </dt><dd className="inline">Luật Bảo vệ dữ liệu cá nhân 2025 và Nghị định 356/2025/NĐ-CP (dữ liệu sinh trắc học là dữ liệu nhạy cảm).</dd></div>
            </dl>
          </div>
          <Section title="Quyền của bạn" items={DATA_SUBJECT_RIGHTS} icon="shield" />
          <label className={cn(card, "flex items-start gap-3 cursor-pointer")}>
            <input
              type="checkbox"
              checked={agree}
              onChange={(e) => setAgree(e.target.checked)}
              className="mt-0.5 h-5 w-5 accent-brand-sky"
              data-testid="face-consent-checkbox"
            />
            <span className="text-[13px]">
              Tôi đã đọc và <b>đồng ý</b> cho Synesis xử lý video khuôn mặt của tôi để xác minh, theo đúng các nội dung trên. Tôi có thể rút lại đồng ý bất cứ lúc nào.
            </span>
          </label>
          <PrimaryButton onClick={acceptConsent} disabled={!agree}>Đồng ý và tiếp tục</PrimaryButton>
          <button type="button" onClick={() => setStage("intro")} className="w-full text-center text-[13px] font-semibold text-white/55">
            Không đồng ý
          </button>
        </>
      )}

      {stage === "camera" && (
        <>
          <div className={cn(card, "flex gap-3")}>
            <Camera className="h-6 w-6 shrink-0 text-brand-sky" />
            <div className="text-[13.5px]">
              <p className="font-bold">Cho phép dùng máy ảnh</p>
              <p className="mt-1 text-white/70">
                Trình duyệt sẽ hỏi quyền dùng camera trước. Camera chỉ bật trong lúc xác minh và tự tắt ngay khi xong. Không ghi âm.
              </p>
              <ul className="mt-2 list-disc pl-4 text-[12.5px] text-white/60">
                <li>Đứng nơi đủ sáng, không đeo khẩu trang, kính râm.</li>
                <li>Giữ điện thoại yên, làm theo 3 lệnh ngắn trên màn hình.</li>
              </ul>
            </div>
          </div>
          <PrimaryButton onClick={requestCamera} testId="face-allow-camera">Cho phép camera và bắt đầu</PrimaryButton>
          {allowSkip && <SkipButton onClick={skip} />}
        </>
      )}

      {stage === "running" && (
        <div className="space-y-3">
          <div className="relative mx-auto aspect-[3/4] w-full max-w-[300px] overflow-hidden rounded-[40%] border-4 border-brand-sky/70 bg-black">
            <video ref={videoRef} playsInline muted autoPlay className="h-full w-full -scale-x-100 object-cover" data-testid="face-video" />
          </div>
          <p className="text-center text-[18px] font-extrabold" aria-live="assertive" data-testid="face-prompt">{prompt || "Đang mở camera…"}</p>
          <div className="h-1.5 rounded-full bg-white/10 overflow-hidden">
            <div className="h-full bg-brand-sky transition-all" style={{ width: `${Math.round(progress * 100)}%` }} />
          </div>
          <p className="text-center text-[11.5px] text-white/50">Video không được lưu. Camera tự tắt khi xong.</p>
        </div>
      )}

      {stage === "verified" && (
        <>
          <div className={cn(card, "flex items-center gap-3 border-emerald-400/40 bg-emerald-400/10")} data-testid="face-verified">
            <ShieldCheck className="h-7 w-7 text-emerald-300" />
            <div className="text-[13.5px]">
              <p className="font-bold">Đã xác minh khuôn mặt</p>
              <p className="text-white/70">
                Hiệu lực đến {record.expiresAt ? new Date(record.expiresAt).toLocaleDateString("vi-VN") : "—"} · {provider.labelVi}
              </p>
            </div>
          </div>
          <button type="button" onClick={withdraw} className="w-full text-center text-[12.5px] font-semibold text-white/55 underline" data-testid="face-withdraw">
            Rút lại đồng ý và xoá kết quả
          </button>
        </>
      )}

      {(stage === "failed" || stage === "denied" || stage === "blocked") && (
        <>
          <div className={cn(card, "flex gap-3 border-amber-400/40 bg-amber-400/10")} role="alert" data-testid="face-error">
            {stage === "denied" ? <CameraOff className="h-6 w-6 shrink-0 text-amber-300" /> : <X className="h-6 w-6 shrink-0 text-amber-300" />}
            <p className="text-[13.5px]">{message}</p>
          </div>
          {stage !== "blocked" && <PrimaryButton onClick={() => setStage("camera")}>Thử lại</PrimaryButton>}
          {allowSkip && <SkipButton onClick={skip} />}
        </>
      )}
    </div>
  );
}

function Section({ title, items, icon }: { title: string; items: string[]; icon: "check" | "shield" }) {
  const Icon = icon === "check" ? Check : ShieldCheck;
  return (
    <div className="rounded-2xl bg-white/[0.06] border border-white/10 p-3.5">
      <p className="text-[13.5px] font-bold">{title}</p>
      <ul className="mt-2 space-y-1.5">
        {items.map((t) => (
          <li key={t} className="flex gap-2 text-[12.5px] text-white/75">
            <Icon className="mt-0.5 h-4 w-4 shrink-0 text-brand-sky" />
            <span>{t}</span>
          </li>
        ))}
      </ul>
    </div>
  );
}

function PrimaryButton({ children, onClick, disabled, testId }: { children: React.ReactNode; onClick: () => void; disabled?: boolean; testId?: string }) {
  const [busy, setBusy] = React.useState(false);
  return (
    <button
      type="button"
      data-testid={testId}
      disabled={disabled || busy}
      onClick={async () => {
        setBusy(true);
        try {
          await onClick();
        } finally {
          setBusy(false);
        }
      }}
      className="flex w-full h-12 items-center justify-center gap-2 rounded-lg bg-brand text-white font-bold text-[15px] hover:bg-brand-500 active:scale-[0.98] transition-all disabled:bg-white/10 disabled:text-white/40"
    >
      {busy && <Loader2 className="h-4 w-4 animate-spin" />}
      {children}
    </button>
  );
}

function SkipButton({ onClick }: { onClick: () => void }) {
  return (
    <button type="button" onClick={onClick} className="mt-2 w-full text-center text-[13px] font-semibold text-white/55" data-testid="face-skip">
      Để sau
    </button>
  );
}
