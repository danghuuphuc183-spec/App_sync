/**
 * XÁC MINH KHUÔN MẶT (SELFIE VIDEO / LIVENESS) — chính sách, đồng ý và quyền lợi.
 *
 * Căn cứ pháp lý (cần luật sư xác nhận trước khi vận hành chính thức):
 *  - Luật Bảo vệ dữ liệu cá nhân số 91/2025/QH15 và Nghị định 356/2025/NĐ-CP (hiệu lực 01/01/2026):
 *    dữ liệu sinh trắc học (khuôn mặt) là DỮ LIỆU CÁ NHÂN NHẠY CẢM → phải có sự đồng ý riêng,
 *    rõ ràng, tự nguyện; thông báo mục đích, loại dữ liệu, thời gian lưu; cho phép rút lại đồng ý.
 *  - Nghị định 147/2024/NĐ-CP: chỉ yêu cầu xác thực tài khoản bằng SỐ ĐIỆN THOẠI (đã có ở bước OTP).
 *    NĐ 147 KHÔNG bắt buộc xác minh khuôn mặt — xác minh khuôn mặt là lựa chọn an toàn của Synesis.
 *
 * Nguyên tắc thiết kế:
 *  1. Tối thiểu hoá: video chỉ xử lý trong bộ nhớ, KHÔNG lưu, KHÔNG tải lên máy chủ Synesis.
 *     Chỉ lưu kết quả (đạt/không đạt), thời điểm, phiên bản văn bản đồng ý.
 *  2. Không suy đoán giới tính, tuổi, dân tộc, cảm xúc từ khuôn mặt.
 *  3. Tự nguyện: từ chối không khoá app; chỉ khoá đúng các tính năng an toàn được liệt kê.
 *  4. Rút lại đồng ý bất cứ lúc nào → xoá kết quả, gỡ nhãn "Đã xác minh".
 *  5. Người dưới 18 tuổi không được xác minh sinh trắc học (và không dùng app ghép bạn tập).
 */

/** Phiên bản văn bản đồng ý. Đổi nội dung → tăng phiên bản → người dùng phải đồng ý lại. */
export const FACE_CONSENT_VERSION = "2027-01-01.v1";

export const FACE_POLICY = {
  /** Kết quả xác minh có hiệu lực 12 tháng, sau đó xác minh lại */
  VALID_DAYS: 365,
  /** Tối đa số lần thử trong 24 giờ, quá thì khoá 24 giờ (chống dò thử) */
  MAX_ATTEMPTS_PER_DAY: 5,
  LOCK_HOURS: 24,
  /** Video/khung hình gốc lưu 0 giây: xử lý xong là xoá khỏi bộ nhớ */
  RAW_MEDIA_RETENTION_SECONDS: 0,
  MIN_AGE: 18,
} as const;

/** Các hành động bắt buộc đã xác minh khuôn mặt (GĐ 1 theo lộ trình xác minh) */
export type GatedAction =
  | "host_keo_as_female" // Host kèo là nữ
  | "create_female_only_keo" // Tạo kèo chỉ nữ
  | "join_female_only_keo" // Tham gia kèo chỉ nữ
  | "pacer_ambassador"; // Nhận vai trò Pacer đại sứ

export const GATED_ACTION_LABEL: Record<GatedAction, string> = {
  host_keo_as_female: "Làm Host kèo (tài khoản nữ)",
  create_female_only_keo: "Tạo kèo chỉ nữ",
  join_female_only_keo: "Tham gia kèo chỉ nữ",
  pacer_ambassador: "Trở thành Pacer đại sứ",
};

export type FaceStatus = "none" | "verified" | "failed" | "withdrawn";

export interface FaceConsent {
  version: string;
  acceptedAt: string;
  /** Đồng ý riêng cho xử lý dữ liệu sinh trắc học (không gộp với điều khoản chung) */
  biometric: true;
}

export interface FaceVerificationRecord {
  status: FaceStatus;
  consent: FaceConsent | null;
  verifiedAt: string | null;
  expiresAt: string | null;
  /** Cách xác minh: thử nghiệm trên thiết bị, hoặc qua nhà cung cấp eKYC được cấp phép */
  method: "on_device_demo" | "ekyc_provider" | null;
  /** Dấu thời gian các lần thử (chỉ thời gian, không kèm hình ảnh) */
  attempts: string[];
  lockedUntil: string | null;
}

export const EMPTY_RECORD: FaceVerificationRecord = {
  status: "none",
  consent: null,
  verifiedAt: null,
  expiresAt: null,
  method: null,
  attempts: [],
  lockedUntil: null,
};

const HOUR = 3600_000;
const DAY = 24 * HOUR;
const ms = (d: Date | string) => (typeof d === "string" ? new Date(d).getTime() : d.getTime());

/* ------------------------------------------------------------------ */
/* Quyền lợi & đảm bảo — hiển thị nguyên văn cho người dùng             */
/* ------------------------------------------------------------------ */

export const FACE_BENEFITS: string[] = [
  "Nhãn “Đã xác minh” trên hồ sơ — người khác biết bạn là người thật, khớp ảnh đại diện.",
  "Được làm Host kèo và tạo kèo chỉ nữ (với tài khoản nữ).",
  "Được tham gia kèo chỉ nữ.",
  "Ưu tiên ghép với những người cũng đã xác minh.",
  "Đủ điều kiện ứng tuyển Pacer đại sứ.",
];

export const FACE_GUARANTEES: string[] = [
  "Video chỉ được xử lý ngay trên điện thoại của bạn và xoá ngay sau khi xét — Synesis không lưu, không tải video lên máy chủ.",
  "Synesis chỉ lưu kết quả: đạt hay không đạt, thời điểm, phiên bản văn bản đồng ý.",
  "Không dùng khuôn mặt để đoán giới tính, tuổi, dân tộc hay cảm xúc; không dùng cho quảng cáo; không bán hay chia sẻ cho bên thứ ba.",
  "Việc xác minh là tự nguyện. Từ chối không ảnh hưởng các tính năng khác, chỉ các tính năng an toàn nêu trên cần xác minh.",
  "Bạn rút lại đồng ý bất cứ lúc nào trong Hồ sơ → Xác minh khuôn mặt; kết quả bị xoá ngay và nhãn được gỡ.",
  "Kết quả có hiệu lực 12 tháng; sau đó app mời bạn xác minh lại.",
];

/** Quyền của chủ thể dữ liệu (Luật BVDLCN 2025) — tóm tắt cho người dùng */
export const DATA_SUBJECT_RIGHTS: string[] = [
  "Được biết mục đích, loại dữ liệu và thời gian lưu trước khi đồng ý.",
  "Đồng ý hoặc không đồng ý; đồng ý phải do bạn tự đánh dấu, không có ô chọn sẵn.",
  "Xem kết quả xác minh đang lưu về bạn.",
  "Rút lại đồng ý và yêu cầu xoá kết quả bất cứ lúc nào.",
  "Phản đối, hạn chế xử lý; khiếu nại qua mục Hỗ trợ trong app hoặc tới cơ quan có thẩm quyền.",
];

export const FACE_PURPOSE =
  "Xác nhận bạn là người thật và đang trực tiếp dùng tài khoản, để giữ an toàn cho các buổi tập gặp mặt ngoài đời, đặc biệt là kèo chỉ nữ và kèo do Host nữ dẫn.";

/* ------------------------------------------------------------------ */
/* Chính sách                                                           */
/* ------------------------------------------------------------------ */

export interface PersonForGate {
  gender: "male" | "female" | "other" | "unspecified";
}

/** Hành động này có bắt buộc xác minh khuôn mặt với người này không */
export function requiresFaceVerification(action: GatedAction, person: PersonForGate): boolean {
  switch (action) {
    case "host_keo_as_female":
      return person.gender === "female";
    case "create_female_only_keo":
    case "join_female_only_keo":
    case "pacer_ambassador":
      return true;
  }
}

export function isVerificationValid(r: FaceVerificationRecord, now: Date | string = new Date()): boolean {
  return (
    r.status === "verified" &&
    !!r.expiresAt &&
    ms(r.expiresAt) > ms(now) &&
    r.consent?.version === FACE_CONSENT_VERSION
  );
}

export function checkFaceGate(
  action: GatedAction,
  person: PersonForGate,
  r: FaceVerificationRecord,
  now: Date | string = new Date()
): { ok: boolean; reasonVi: string } {
  if (!requiresFaceVerification(action, person)) return { ok: true, reasonVi: "" };
  if (isVerificationValid(r, now)) return { ok: true, reasonVi: "" };
  const expired = r.status === "verified" && !!r.expiresAt && ms(r.expiresAt) <= ms(now);
  return {
    ok: false,
    reasonVi: expired
      ? `Xác minh khuôn mặt đã hết hạn. Xác minh lại để ${GATED_ACTION_LABEL[action].toLowerCase()}.`
      : `Cần xác minh khuôn mặt để ${GATED_ACTION_LABEL[action].toLowerCase()}. Việc này giúp kèo an toàn cho mọi người.`,
  };
}

/** Tuổi tròn theo năm sinh (onboarding chỉ hỏi năm sinh) */
export function ageFromBirthYear(birthYear: number, now: Date | string = new Date()): number {
  return new Date(ms(now)).getFullYear() - birthYear;
}

export function canStartVerification(
  r: FaceVerificationRecord,
  opts: { birthYear?: number | null; now?: Date | string } = {}
): { ok: boolean; reasonVi: string } {
  const now = opts.now ?? new Date();
  if (opts.birthYear && ageFromBirthYear(opts.birthYear, now) < FACE_POLICY.MIN_AGE) {
    return { ok: false, reasonVi: "Xác minh khuôn mặt chỉ dành cho người từ 18 tuổi." };
  }
  if (r.lockedUntil && ms(r.lockedUntil) > ms(now)) {
    return { ok: false, reasonVi: "Bạn đã thử quá nhiều lần. Vui lòng thử lại sau 24 giờ." };
  }
  return { ok: true, reasonVi: "" };
}

/* ------------------------------------------------------------------ */
/* Chuyển trạng thái (hàm thuần — không đụng localStorage)              */
/* ------------------------------------------------------------------ */

export function giveConsent(r: FaceVerificationRecord, now: Date | string = new Date()): FaceVerificationRecord {
  return { ...r, consent: { version: FACE_CONSENT_VERSION, acceptedAt: new Date(ms(now)).toISOString(), biometric: true } };
}

/** Ghi nhận 1 lần thử. Chỉ hợp lệ khi đã có đồng ý đúng phiên bản. */
export function recordAttempt(
  r: FaceVerificationRecord,
  passed: boolean,
  method: NonNullable<FaceVerificationRecord["method"]>,
  now: Date | string = new Date()
): FaceVerificationRecord {
  if (r.consent?.version !== FACE_CONSENT_VERSION) throw new Error("Chưa có đồng ý xử lý dữ liệu sinh trắc học");
  const nowMs = ms(now);
  const iso = new Date(nowMs).toISOString();
  const attempts = [...r.attempts.filter((a) => nowMs - ms(a) < DAY), iso];
  if (passed) {
    return {
      ...r,
      status: "verified",
      verifiedAt: iso,
      expiresAt: new Date(nowMs + FACE_POLICY.VALID_DAYS * DAY).toISOString(),
      method,
      attempts,
      lockedUntil: null,
    };
  }
  const locked = attempts.length >= FACE_POLICY.MAX_ATTEMPTS_PER_DAY;
  return {
    ...r,
    status: r.status === "verified" && isVerificationValid(r, now) ? "verified" : "failed",
    attempts,
    lockedUntil: locked ? new Date(nowMs + FACE_POLICY.LOCK_HOURS * HOUR).toISOString() : null,
  };
}

/** Rút lại đồng ý: xoá kết quả và đồng ý; chỉ giữ lịch sử số lần thử để chống dò thử */
export function withdrawConsent(r: FaceVerificationRecord): FaceVerificationRecord {
  return { ...EMPTY_RECORD, status: "withdrawn", attempts: r.attempts, lockedUntil: r.lockedUntil };
}

/** Nhắc lại tối đa 1 lần / 30 ngày khi đăng nhập — không làm phiền, không ép buộc */
export const LOGIN_PROMPT_EVERY_DAYS = 30;

/**
 * Sau khi ĐĂNG NHẬP (tài khoản đã có): có đưa người dùng tới màn xác minh khuôn mặt không.
 * Chỉ nhắc tài khoản nữ chưa xác minh (nhóm được bảo vệ bởi kèo chỉ nữ / Host nữ).
 * Tài khoản mới luôn gặp bước xác minh trong luồng thiết lập (/bat-dau) và có thể "Để sau".
 */
export function shouldPromptAfterLogin(
  person: PersonForGate,
  r: FaceVerificationRecord,
  lastPromptAt: string | null,
  now: Date | string = new Date()
): boolean {
  if (person.gender !== "female") return false;
  if (isVerificationValid(r, now)) return false;
  if (r.status === "withdrawn") return false; // tôn trọng quyết định rút lại đồng ý
  if (lastPromptAt && ms(now) - ms(lastPromptAt) < LOGIN_PROMPT_EVERY_DAYS * DAY) return false;
  return true;
}
