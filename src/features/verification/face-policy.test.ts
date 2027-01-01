import { describe, expect, it } from "vitest";
import {
  EMPTY_RECORD,
  FACE_CONSENT_VERSION,
  FACE_POLICY,
  canStartVerification,
  checkFaceGate,
  giveConsent,
  isVerificationValid,
  recordAttempt,
  requiresFaceVerification,
  withdrawConsent,
} from "./face-policy";

const NOW = "2027-01-01T08:00:00.000Z";
const consented = giveConsent(EMPTY_RECORD, NOW);

describe("Chính sách xác minh khuôn mặt", () => {
  it("chỉ bắt buộc với Host nữ, kèo chỉ nữ và Pacer đại sứ", () => {
    expect(requiresFaceVerification("host_keo_as_female", { gender: "female" })).toBe(true);
    expect(requiresFaceVerification("host_keo_as_female", { gender: "male" })).toBe(false);
    expect(requiresFaceVerification("join_female_only_keo", { gender: "female" })).toBe(true);
    expect(requiresFaceVerification("create_female_only_keo", { gender: "female" })).toBe(true);
    expect(requiresFaceVerification("pacer_ambassador", { gender: "male" })).toBe(true);
  });

  it("chặn kèo chỉ nữ khi chưa xác minh, mở khi đã xác minh", () => {
    const gate = checkFaceGate("join_female_only_keo", { gender: "female" }, EMPTY_RECORD, NOW);
    expect(gate.ok).toBe(false);
    expect(gate.reasonVi).toContain("xác minh khuôn mặt");
    const verified = recordAttempt(consented, true, "on_device_demo", NOW);
    expect(checkFaceGate("join_female_only_keo", { gender: "female" }, verified, NOW).ok).toBe(true);
  });

  it("nam làm Host kèo thường không cần xác minh", () => {
    expect(checkFaceGate("host_keo_as_female", { gender: "male" }, EMPTY_RECORD, NOW).ok).toBe(true);
  });

  it("không ghi nhận lần thử khi chưa đồng ý xử lý dữ liệu sinh trắc học", () => {
    expect(() => recordAttempt(EMPTY_RECORD, true, "on_device_demo", NOW)).toThrow();
  });

  it("kết quả hết hạn sau 12 tháng", () => {
    const v = recordAttempt(consented, true, "on_device_demo", NOW);
    expect(isVerificationValid(v, "2027-12-31T08:00:00.000Z")).toBe(true);
    expect(isVerificationValid(v, "2028-01-02T08:00:00.000Z")).toBe(false);
    expect(checkFaceGate("join_female_only_keo", { gender: "female" }, v, "2028-01-02T08:00:00.000Z").reasonVi).toContain("hết hạn");
  });

  it("đổi phiên bản văn bản đồng ý thì kết quả cũ không còn hiệu lực", () => {
    const v = recordAttempt(consented, true, "on_device_demo", NOW);
    const old = { ...v, consent: { ...v.consent!, version: "2026-01-01.v0" } };
    expect(isVerificationValid(old, NOW)).toBe(false);
    expect(v.consent?.version).toBe(FACE_CONSENT_VERSION);
  });

  it(`khoá 24 giờ sau ${FACE_POLICY.MAX_ATTEMPTS_PER_DAY} lần trượt trong ngày`, () => {
    let r = consented;
    for (let i = 0; i < FACE_POLICY.MAX_ATTEMPTS_PER_DAY; i++) {
      r = recordAttempt(r, false, "on_device_demo", new Date(Date.parse(NOW) + i * 60_000));
    }
    expect(r.status).toBe("failed");
    expect(canStartVerification(r, { now: "2027-01-01T12:00:00.000Z" }).ok).toBe(false);
    expect(canStartVerification(r, { now: "2027-01-02T09:00:00.000Z" }).ok).toBe(true);
  });

  it("người dưới 18 tuổi không được xác minh sinh trắc học", () => {
    expect(canStartVerification(EMPTY_RECORD, { birthYear: 2010, now: NOW }).ok).toBe(false);
    expect(canStartVerification(EMPTY_RECORD, { birthYear: 2008, now: NOW }).ok).toBe(true);
  });

  it("rút lại đồng ý xoá kết quả và đồng ý, gỡ quyền", () => {
    const v = recordAttempt(consented, true, "on_device_demo", NOW);
    const w = withdrawConsent(v);
    expect(w.status).toBe("withdrawn");
    expect(w.consent).toBeNull();
    expect(w.verifiedAt).toBeNull();
    expect(checkFaceGate("join_female_only_keo", { gender: "female" }, w, NOW).ok).toBe(false);
  });

  it("bản ghi không có trường nào chứa hình ảnh hay video", () => {
    const v = recordAttempt(consented, true, "on_device_demo", NOW);
    const keys = Object.keys(v).join(",");
    expect(keys).not.toMatch(/image|photo|video|frame|face(?!_)|template|embedding/i);
  });
});

import { shouldPromptAfterLogin } from "./face-policy";

describe("Nhắc xác minh khi đăng nhập", () => {
  it("nhắc tài khoản nữ chưa xác minh, tối đa 1 lần / 30 ngày", () => {
    expect(shouldPromptAfterLogin({ gender: "female" }, EMPTY_RECORD, null, NOW)).toBe(true);
    expect(shouldPromptAfterLogin({ gender: "female" }, EMPTY_RECORD, "2026-12-20T08:00:00.000Z", NOW)).toBe(false);
    expect(shouldPromptAfterLogin({ gender: "female" }, EMPTY_RECORD, "2026-11-01T08:00:00.000Z", NOW)).toBe(true);
  });
  it("không nhắc nam, người đã xác minh, hoặc người đã rút lại đồng ý", () => {
    expect(shouldPromptAfterLogin({ gender: "male" }, EMPTY_RECORD, null, NOW)).toBe(false);
    const v = recordAttempt(consented, true, "on_device_demo", NOW);
    expect(shouldPromptAfterLogin({ gender: "female" }, v, null, NOW)).toBe(false);
    expect(shouldPromptAfterLogin({ gender: "female" }, withdrawConsent(v), null, NOW)).toBe(false);
  });
});
