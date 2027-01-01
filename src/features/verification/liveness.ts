/**
 * KIỂM TRA NGƯỜI THẬT (LIVENESS) — phân tích khung hình thu nhỏ, ngay trên thiết bị.
 *
 * Quy trình: app đưa ra thử thách ngẫu nhiên (quay trái, quay phải, lại gần…). Mỗi thử thách gồm
 * pha "giữ yên" rồi pha "thực hiện". Người thật tạo mẫu: yên → chuyển động rõ → yên.
 *  - Ảnh in / ảnh trên màn hình giữ cố định: không có chuyển động ở pha thực hiện → trượt.
 *  - Camera bị che / tối / trống: độ tương phản vùng giữa quá thấp → trượt.
 *  - Rung lắc liên tục (video quay lén cầm tay): không giữ yên được → trượt.
 *  - Quay trái/phải: trọng tâm chuyển động phải lệch đúng phía (ảnh selfie đã lật gương).
 *
 * GIỚI HẠN (ghi rõ để không nói quá): đây là kiểm tra cơ bản chống ảnh tĩnh, CHƯA chống được
 * video phát lại tinh vi hay mặt nạ, và KHÔNG đối chiếu khuôn mặt với ảnh hồ sơ. Bản chính thức
 * cần nhà cung cấp eKYC có chứng nhận chống giả mạo (ISO/IEC 30107-3 PAD) qua FaceVerificationProvider.
 *
 * Khung hình chỉ là mảng độ sáng 48×36 trong bộ nhớ, không lưu, không gửi đi.
 */

export interface GrayFrame {
  w: number;
  h: number;
  /** Độ sáng 0–255, dài w*h */
  data: Uint8ClampedArray | number[];
}

export type Challenge = "turn_left" | "turn_right" | "move_closer" | "nod";

export const CHALLENGE_TEXT: Record<Challenge, string> = {
  turn_left: "Quay mặt sang TRÁI",
  turn_right: "Quay mặt sang PHẢI",
  move_closer: "Đưa mặt LẠI GẦN camera",
  nod: "GẬT ĐẦU một lần",
};

export const LIVENESS = {
  FRAME_W: 48,
  FRAME_H: 36,
  /** Chuyển động trung bình tối thiểu ở pha thực hiện (thang 0–255) */
  MIN_ACTION_MOTION: 6,
  /** Chuyển động trung bình tối đa ở pha giữ yên */
  MAX_HOLD_MOTION: 5,
  /** Độ lệch chuẩn độ sáng tối thiểu ở vùng giữa (không bị che / không trống) */
  MIN_CENTER_CONTRAST: 12,
  /** Độ lệch trọng tâm tối thiểu (−1…1) cho quay trái/phải */
  MIN_SIDE_SHIFT: 0.08,
  CHALLENGES_PER_SESSION: 3,
} as const;

/** Chọn thử thách ngẫu nhiên, không lặp, luôn có ít nhất 1 thử thách quay trái/phải */
export function pickChallenges(rand: () => number = Math.random, n: number = LIVENESS.CHALLENGES_PER_SESSION): Challenge[] {
  const side: Challenge = rand() < 0.5 ? "turn_left" : "turn_right";
  const pool: Challenge[] = (["turn_left", "turn_right", "move_closer", "nod"] as Challenge[]).filter((c) => c !== side);
  for (let i = pool.length - 1; i > 0; i--) {
    const j = Math.floor(rand() * (i + 1));
    [pool[i], pool[j]] = [pool[j]!, pool[i]!];
  }
  const out = [side, ...pool.slice(0, Math.max(0, n - 1))];
  // đảo vị trí thử thách quay để không đoán trước được
  const k = Math.floor(rand() * out.length);
  [out[0], out[k]] = [out[k]!, out[0]!];
  return out;
}

export function meanAbsDiff(a: GrayFrame, b: GrayFrame): number {
  const n = Math.min(a.data.length, b.data.length);
  if (!n) return 0;
  let s = 0;
  for (let i = 0; i < n; i++) s += Math.abs((a.data[i] as number) - (b.data[i] as number));
  return s / n;
}

/** Trọng tâm ngang của chuyển động giữa 2 khung: −1 (mép trái ảnh) … +1 (mép phải ảnh) */
export function motionCentroidX(a: GrayFrame, b: GrayFrame): number {
  let sw = 0;
  let sx = 0;
  for (let y = 0; y < a.h; y++) {
    for (let x = 0; x < a.w; x++) {
      const i = y * a.w + x;
      const d = Math.abs((a.data[i] as number) - (b.data[i] as number));
      if (d < 10) continue; // bỏ nhiễu cảm biến
      sw += d;
      sx += d * x;
    }
  }
  if (!sw) return 0;
  return (sx / sw / (a.w - 1)) * 2 - 1;
}

/** Độ lệch chuẩn độ sáng vùng giữa 50% khung hình */
export function centerContrast(f: GrayFrame): number {
  const x0 = Math.floor(f.w * 0.25), x1 = Math.ceil(f.w * 0.75);
  const y0 = Math.floor(f.h * 0.25), y1 = Math.ceil(f.h * 0.75);
  let n = 0, s = 0, s2 = 0;
  for (let y = y0; y < y1; y++) {
    for (let x = x0; x < x1; x++) {
      const v = f.data[y * f.w + x] as number;
      n++; s += v; s2 += v * v;
    }
  }
  if (!n) return 0;
  const m = s / n;
  return Math.sqrt(Math.max(0, s2 / n - m * m));
}

const avg = (xs: number[]) => (xs.length ? xs.reduce((a, b) => a + b, 0) / xs.length : 0);

function phaseMotion(frames: GrayFrame[]): number {
  const ds: number[] = [];
  for (let i = 1; i < frames.length; i++) ds.push(meanAbsDiff(frames[i - 1]!, frames[i]!));
  return avg(ds);
}

export interface ChallengeCapture {
  challenge: Challenge;
  /** Khung hình pha giữ yên (trước khi hiện lệnh) */
  hold: GrayFrame[];
  /** Khung hình pha thực hiện lệnh */
  action: GrayFrame[];
  /** Ảnh đã lật gương như màn hình selfie (mặc định true) */
  mirrored?: boolean;
}

export interface ChallengeResult {
  challenge: Challenge;
  passed: boolean;
  holdMotion: number;
  actionMotion: number;
  contrast: number;
  sideShift: number;
  reasonVi: string;
}

export function evaluateChallenge(c: ChallengeCapture): ChallengeResult {
  const holdMotion = phaseMotion(c.hold);
  const all = [...c.hold, ...c.action];
  const contrast = avg(all.map(centerContrast));
  // Độ dịch chuyển lớn nhất so với khung cuối pha giữ yên (người thật quay/gật rõ ràng một lần)
  const base = c.hold[c.hold.length - 1] ?? c.action[0];
  const actionMotion = base ? Math.max(0, ...c.action.map((f) => meanAbsDiff(base, f))) : 0;
  const shifts = base ? c.action.map((f) => motionCentroidX(base, f)) : [];
  let sideShift = avg(shifts);
  // Ảnh selfie lật gương: người dùng quay sang TRÁI của họ → hình di chuyển sang TRÁI màn hình
  if (c.mirrored === false) sideShift = -sideShift;
  const r = { challenge: c.challenge, holdMotion, actionMotion, contrast, sideShift };

  if (!c.hold.length || c.action.length < 2) return { ...r, passed: false, reasonVi: "Không đủ khung hình, vui lòng thử lại" };
  if (contrast < LIVENESS.MIN_CENTER_CONTRAST) return { ...r, passed: false, reasonVi: "Không thấy rõ khuôn mặt: kiểm tra ánh sáng và không che camera" };
  if (holdMotion > LIVENESS.MAX_HOLD_MOTION) return { ...r, passed: false, reasonVi: "Giữ điện thoại yên hơn khi chờ lệnh" };
  if (actionMotion < LIVENESS.MIN_ACTION_MOTION) return { ...r, passed: false, reasonVi: "Chưa thấy bạn thực hiện lệnh" };
  if (c.challenge === "turn_left" && sideShift > -LIVENESS.MIN_SIDE_SHIFT) return { ...r, passed: false, reasonVi: "Hãy quay mặt sang trái rõ hơn" };
  if (c.challenge === "turn_right" && sideShift < LIVENESS.MIN_SIDE_SHIFT) return { ...r, passed: false, reasonVi: "Hãy quay mặt sang phải rõ hơn" };
  return { ...r, passed: true, reasonVi: "" };
}

export interface LivenessResult {
  passed: boolean;
  results: ChallengeResult[];
  reasonVi: string;
}

export function evaluateSession(caps: ChallengeCapture[]): LivenessResult {
  const results = caps.map(evaluateChallenge);
  const failed = results.find((r) => !r.passed);
  const passed = results.length >= 1 && !failed;
  return { passed, results, reasonVi: failed?.reasonVi ?? "" };
}

/** Chuyển ImageData RGBA (đã vẽ thu nhỏ) thành khung độ sáng */
export function toGray(rgba: Uint8ClampedArray, w: number, h: number): GrayFrame {
  const data = new Uint8ClampedArray(w * h);
  for (let i = 0, j = 0; j < data.length; i += 4, j++) {
    data[j] = (rgba[i]! * 299 + rgba[i + 1]! * 587 + rgba[i + 2]! * 114) / 1000;
  }
  return { w, h, data };
}
