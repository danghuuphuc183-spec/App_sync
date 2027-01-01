import { describe, expect, it, vi, beforeEach } from "vitest";
import { fireEvent, render, screen, waitFor } from "@testing-library/react";
import { FaceVerificationFlow } from "./face-verification-flow";
import { loadFaceRecord } from "@/features/verification/face-store";

function setCamera(impl: () => Promise<MediaStream>) {
  Object.defineProperty(window, "isSecureContext", { value: true, configurable: true });
  Object.defineProperty(navigator, "mediaDevices", { value: { getUserMedia: vi.fn(impl) }, configurable: true });
  return navigator.mediaDevices.getUserMedia as unknown as ReturnType<typeof vi.fn>;
}

describe("Luồng xác minh khuôn mặt", () => {
  beforeEach(() => window.localStorage.clear());

  it("hiện quyền lợi, cam kết và không mở camera trước khi đồng ý", () => {
    const gum = setCamera(() => Promise.reject(new Error("should not be called")));
    render(<FaceVerificationFlow />);
    expect(screen.getByText("Quyền lợi khi xác minh")).toBeInTheDocument();
    expect(screen.getByText(/không tải video lên máy chủ/)).toBeInTheDocument();
    fireEvent.click(screen.getByText("Bắt đầu xác minh"));
    const btn = screen.getByText("Đồng ý và tiếp tục").closest("button")!;
    expect(btn).toBeDisabled(); // không có ô chọn sẵn
    expect(screen.getByTestId("face-consent-checkbox")).not.toBeChecked();
    expect(gum).not.toHaveBeenCalled();
  });

  it("ghi nhận đồng ý đúng phiên bản rồi mới xin quyền camera", async () => {
    const err = Object.assign(new Error("denied"), { name: "NotAllowedError" });
    const gum = setCamera(() => Promise.reject(err));
    render(<FaceVerificationFlow />);
    fireEvent.click(screen.getByText("Bắt đầu xác minh"));
    fireEvent.click(screen.getByTestId("face-consent-checkbox"));
    fireEvent.click(screen.getByText("Đồng ý và tiếp tục"));
    expect(loadFaceRecord().consent?.biometric).toBe(true);
    fireEvent.click(screen.getByTestId("face-allow-camera"));
    await waitFor(() => expect(screen.getByTestId("face-error")).toHaveTextContent("từ chối quyền máy ảnh"));
    expect(gum).toHaveBeenCalledWith(expect.objectContaining({ audio: false, video: expect.objectContaining({ facingMode: "user" }) }));
    expect(loadFaceRecord().status).toBe("none"); // từ chối camera không bị tính là trượt
  });

  it("cho phép bỏ qua ở bước đăng nhập", () => {
    const onDone = vi.fn();
    render(<FaceVerificationFlow onDone={onDone} />);
    fireEvent.click(screen.getByTestId("face-skip"));
    expect(onDone).toHaveBeenCalledWith("skipped");
  });

  it("người dưới 18 tuổi không được xác minh", () => {
    render(<FaceVerificationFlow birthYear={new Date().getFullYear() - 16} />);
    expect(screen.getByTestId("face-blocked")).toHaveTextContent("18 tuổi");
  });
});
