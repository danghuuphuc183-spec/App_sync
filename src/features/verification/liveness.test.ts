import { describe, expect, it } from "vitest";
import { LIVENESS, evaluateChallenge, evaluateSession, pickChallenges, toGray, type GrayFrame } from "./liveness";

const W = LIVENESS.FRAME_W;
const H = LIVENESS.FRAME_H;

/** Khung giả: nền tối, "khuôn mặt" là hình chữ nhật sáng có vân, đặt tại cx */
function face(cx: number, size = 14, noise = 0): GrayFrame {
  const data = new Uint8ClampedArray(W * H);
  for (let y = 0; y < H; y++) {
    for (let x = 0; x < W; x++) {
      const inFace = Math.abs(x - cx) < size / 2 && Math.abs(y - H / 2) < size / 1.6;
      const base = inFace ? 190 + ((x + y) % 3) * 15 : 40;
      data[y * W + x] = base + (noise ? ((x * 7 + y * 13) % 3) - 1 : 0);
    }
  }
  return { w: W, h: H, data };
}
const still = (cx: number, n = 5) => Array.from({ length: n }, () => face(cx));
const moving = (from: number, to: number, n = 6) =>
  Array.from({ length: n }, (_, i) => face(from + ((to - from) * (i + 1)) / n));

describe("Kiểm tra người thật (liveness)", () => {
  it("người thật quay trái: yên → trọng tâm dịch sang trái ảnh → đạt", () => {
    const r = evaluateChallenge({ challenge: "turn_left", hold: still(24), action: moving(24, 14) });
    expect(r.passed).toBe(true);
    expect(r.sideShift).toBeLessThan(0);
  });

  it("người thật quay phải → đạt", () => {
    expect(evaluateChallenge({ challenge: "turn_right", hold: still(24), action: moving(24, 34) }).passed).toBe(true);
  });

  it("quay sai hướng → trượt", () => {
    const r = evaluateChallenge({ challenge: "turn_left", hold: still(24), action: moving(24, 34) });
    expect(r.passed).toBe(false);
    expect(r.reasonVi).toContain("trái");
  });

  it("ảnh in giữ cố định (không chuyển động) → trượt", () => {
    const r = evaluateChallenge({ challenge: "nod", hold: still(24), action: still(24, 6) });
    expect(r.passed).toBe(false);
    expect(r.reasonVi).toContain("Chưa thấy");
  });

  it("camera bị che / tối đen → trượt", () => {
    const black: GrayFrame = { w: W, h: H, data: new Uint8ClampedArray(W * H) };
    const r = evaluateChallenge({ challenge: "nod", hold: [black, black], action: [black, black, black] });
    expect(r.passed).toBe(false);
    expect(r.reasonVi).toContain("khuôn mặt");
  });

  it("rung lắc liên tục ở pha giữ yên → trượt", () => {
    const shaky = [face(14), face(34), face(14), face(34)];
    const r = evaluateChallenge({ challenge: "move_closer", hold: shaky, action: moving(24, 24.1) });
    expect(r.passed).toBe(false);
  });

  it("lại gần camera (khuôn mặt to ra) → đạt", () => {
    const action = Array.from({ length: 6 }, (_, i) => face(24, 14 + (i + 1) * 3));
    expect(evaluateChallenge({ challenge: "move_closer", hold: still(24), action }).passed).toBe(true);
  });

  it("cả phiên chỉ đạt khi mọi thử thách đều đạt", () => {
    const ok = { challenge: "turn_left" as const, hold: still(24), action: moving(24, 14) };
    const bad = { challenge: "nod" as const, hold: still(24), action: still(24) };
    expect(evaluateSession([ok]).passed).toBe(true);
    expect(evaluateSession([ok, bad]).passed).toBe(false);
    expect(evaluateSession([]).passed).toBe(false);
  });

  it("thử thách ngẫu nhiên, không lặp, luôn có quay trái hoặc phải", () => {
    for (let s = 0; s < 50; s++) {
      let seed = s + 1;
      const rand = () => ((seed = (seed * 16807) % 2147483647) / 2147483647);
      const cs = pickChallenges(rand);
      expect(cs).toHaveLength(LIVENESS.CHALLENGES_PER_SESSION);
      expect(new Set(cs).size).toBe(cs.length);
      expect(cs.some((c) => c === "turn_left" || c === "turn_right")).toBe(true);
    }
  });

  it("chuyển RGBA sang độ sáng", () => {
    const g = toGray(new Uint8ClampedArray([255, 255, 255, 255, 0, 0, 0, 255]), 2, 1);
    expect(Array.from(g.data)).toEqual([255, 0]);
  });
});
