/**
 * Lưu KẾT QUẢ xác minh khuôn mặt (không bao giờ lưu hình ảnh / video).
 * Pilot: localStorage trên thiết bị. Khi có bảng Supabase, chỉ đồng bộ các trường của
 * FaceVerificationRecord — không có cột nào chứa dữ liệu khuôn mặt.
 */
import { EMPTY_RECORD, type FaceVerificationRecord } from "./face-policy";
import type { LivenessResult } from "./liveness";

const KEY = "sync.face-verification.v1";
const EVENT = "sync:face-verification";

export function loadFaceRecord(): FaceVerificationRecord {
  if (typeof window === "undefined") return EMPTY_RECORD;
  try {
    const raw = window.localStorage.getItem(KEY);
    if (!raw) return EMPTY_RECORD;
    const p = JSON.parse(raw) as Partial<FaceVerificationRecord>;
    return {
      ...EMPTY_RECORD,
      ...p,
      attempts: Array.isArray(p.attempts) ? p.attempts.filter((a) => typeof a === "string") : [],
    };
  } catch {
    return EMPTY_RECORD;
  }
}

export function saveFaceRecord(r: FaceVerificationRecord) {
  if (typeof window === "undefined") return;
  try {
    window.localStorage.setItem(KEY, JSON.stringify(r));
    window.dispatchEvent(new Event(EVENT));
  } catch {
    /* bỏ qua */
  }
}

export const FACE_RECORD_EVENT = EVENT;

/* ------------------------------------------------------------------ */
/* Nhà cung cấp xác minh                                                */
/* ------------------------------------------------------------------ */

/**
 * Điểm cắm nhà cung cấp eKYC được cấp phép (bản chính thức).
 * Yêu cầu khi chọn nhà cung cấp: chứng nhận chống giả mạo ISO/IEC 30107-3, máy chủ đặt tại Việt Nam,
 * hợp đồng xử lý dữ liệu ghi rõ xoá ảnh ngay sau khi trả kết quả, không dùng để huấn luyện mô hình.
 * Khoá API chỉ đặt ở máy chủ (biến môi trường), không bao giờ đưa vào mã chạy trên trình duyệt.
 */
export interface FaceVerificationProvider {
  id: "on_device_demo" | "ekyc_provider";
  labelVi: string;
  verify(liveness: LivenessResult): Promise<{ passed: boolean; reasonVi: string }>;
}

/** Bản thử nghiệm: chỉ dùng kết quả liveness tính trên thiết bị, không đối chiếu ảnh hồ sơ */
export const onDeviceDemoProvider: FaceVerificationProvider = {
  id: "on_device_demo",
  labelVi: "Bản thử nghiệm trên thiết bị",
  async verify(l) {
    return { passed: l.passed, reasonVi: l.reasonVi };
  },
};

const PROMPT_KEY = "sync.face-verification.login-prompt";
export function loadLastLoginPrompt(): string | null {
  if (typeof window === "undefined") return null;
  try {
    return window.localStorage.getItem(PROMPT_KEY);
  } catch {
    return null;
  }
}
export function saveLastLoginPrompt(at: string = new Date().toISOString()) {
  if (typeof window === "undefined") return;
  try {
    window.localStorage.setItem(PROMPT_KEY, at);
  } catch {
    /* bỏ qua */
  }
}
