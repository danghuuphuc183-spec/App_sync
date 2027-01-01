import * as React from "react";
import { describe, it, expect, beforeEach, vi } from "vitest";
import { render, screen, fireEvent, act } from "@testing-library/react";

const push = vi.fn();
vi.mock("next/navigation", () => ({ useRouter: () => ({ push, replace: push }), usePathname: () => "/dang-nhap" }));

import { AuthProvider } from "@/context/auth-context";
import { AuthFlow } from "./auth-flow";
import { normalizeVnPhone } from "@/features/auth/accounts";

const renderFlow = () => render(<AuthProvider><AuthFlow /></AuthProvider>);

describe("số điện thoại VN", () => {
  it("chuẩn hoá và kiểm tra đầu số", () => {
    expect(normalizeVnPhone("0908 123 456")).toBe("0908123456");
    expect(normalizeVnPhone("+84 912 345 678")).toBe("0912345678");
    expect(normalizeVnPhone("912345678")).toBe("0912345678");
    expect(normalizeVnPhone("0123456789")).toBeNull();
    expect(normalizeVnPhone("09081234")).toBeNull();
  });
});

describe("AuthFlow (bản thử nghiệm: Google + SĐT/PIN, không tự vào tài khoản mẫu)", () => {
  beforeEach(() => {
    window.localStorage.clear();
    push.mockReset();
  });

  const typePhone = (v: string) => fireEvent.change(screen.getByLabelText("Số điện thoại"), { target: { value: v } });

  it("màn chào: Google, đăng nhập và tạo tài khoản bằng SĐT; không có nút vào tài khoản mẫu", () => {
    renderFlow();
    expect(screen.getByRole("tab", { name: "Đăng nhập" })).toHaveAttribute("aria-selected", "true");
    expect(screen.getByRole("button", { name: /Đăng nhập với Google/ })).toBeInTheDocument();
    expect(screen.getByRole("button", { name: /Đăng nhập bằng số điện thoại/ })).toBeInTheDocument();
    fireEvent.click(screen.getByRole("tab", { name: "Đăng ký" }));
    expect(screen.getByRole("button", { name: /Đăng ký với Google/ })).toBeInTheDocument();
    expect(screen.getByRole("button", { name: /Đăng ký bằng số điện thoại/ })).toBeInTheDocument();
    expect(screen.getByRole("link", { name: "Chính sách quyền riêng tư" })).toHaveAttribute("href", "/quyen-rieng-tu");
    expect(screen.queryByText(/danghuuphuc|Tài khoản Google mẫu/)).not.toBeInTheDocument();
  });

  it("mở app lần đầu không tự đăng nhập vào tài khoản của người khác", () => {
    renderFlow();
    expect(window.localStorage.getItem("sync_sport_auth_session_v1")).toBeNull();
  });

  it("tạo tài khoản mới bằng SĐT + PIN → /bat-dau, hồ sơ mang đúng tên và số của người đó", async () => {
    renderFlow();
    fireEvent.click(screen.getByRole("tab", { name: "Đăng ký" }));
    fireEvent.click(screen.getByRole("button", { name: /Đăng ký bằng số điện thoại/ }));
    typePhone("0912 345 678");
    fireEvent.click(screen.getByRole("button", { name: "Tiếp tục" }));
    fireEvent.change(screen.getByPlaceholderText("VD: Nguyễn Văn A"), { target: { value: "Lan Anh" } });
    fireEvent.change(screen.getByLabelText("Tạo mã PIN"), { target: { value: "123456" } });
    fireEvent.change(screen.getByLabelText("Nhập lại mã PIN"), { target: { value: "123456" } });
    fireEvent.click(screen.getByRole("button", { name: "Tạo tài khoản" }));
    expect(await screen.findByRole("alert")).toHaveTextContent("quá dễ đoán");

    fireEvent.change(screen.getByLabelText("Tạo mã PIN"), { target: { value: "271828" } });
    fireEvent.change(screen.getByLabelText("Nhập lại mã PIN"), { target: { value: "271828" } });
    await act(async () => { fireEvent.click(screen.getByRole("button", { name: "Tạo tài khoản" })); });
    expect(push).toHaveBeenCalledWith("/bat-dau");
    const saved = JSON.parse(window.localStorage.getItem("sync_sport_auth_session_v1")!);
    expect(saved.name).toBe("Lan Anh");
    expect(saved.phone).toBe("0912345678");
    expect(saved.email).toBe("");
    expect(saved.isSurveyCompleted).toBe(false);
    expect(saved.id).not.toMatch(/danghuuphuc|athlete/);
  });

  it("số đã có tài khoản không tạo trùng; đăng nhập sai PIN báo lỗi, đúng PIN vào lại đúng tài khoản", async () => {
    window.localStorage.setItem("sync.pilot.local-accounts.v1", JSON.stringify({
      "0987654321": { id: "usr_local_0987654321", name: "Minh Khoa", pin: "314159", onboarded: true },
    }));
    renderFlow();
    fireEvent.click(screen.getByRole("tab", { name: "Đăng ký" }));
    fireEvent.click(screen.getByRole("button", { name: /Đăng ký bằng số điện thoại/ }));
    typePhone("0987654321");
    fireEvent.click(screen.getByRole("button", { name: "Tiếp tục" }));
    fireEvent.change(screen.getByPlaceholderText("VD: Nguyễn Văn A"), { target: { value: "Người khác" } });
    fireEvent.change(screen.getByLabelText("Tạo mã PIN"), { target: { value: "592653" } });
    fireEvent.change(screen.getByLabelText("Nhập lại mã PIN"), { target: { value: "592653" } });
    await act(async () => { fireEvent.click(screen.getByRole("button", { name: "Tạo tài khoản" })); });
    expect(screen.getByRole("alert")).toHaveTextContent("đã có tài khoản");

    fireEvent.click(screen.getByRole("tab", { name: "Đăng nhập" }));
    fireEvent.change(screen.getByLabelText("Mã PIN"), { target: { value: "000001" } });
    await act(async () => { fireEvent.click(screen.getByRole("button", { name: "Đăng nhập" })); });
    expect(screen.getByRole("alert")).toHaveTextContent("Sai số điện thoại hoặc mã PIN");

    fireEvent.change(screen.getByLabelText("Mã PIN"), { target: { value: "314159" } });
    await act(async () => { fireEvent.click(screen.getByRole("button", { name: "Đăng nhập" })); });
    const saved = JSON.parse(window.localStorage.getItem("sync_sport_auth_session_v1")!);
    expect(saved.name).toBe("Minh Khoa");
    expect(saved.isSurveyCompleted).toBe(true);
  });

  it("Google khi chưa cấu hình máy chủ: báo lỗi rõ ràng, không vào tài khoản mẫu", async () => {
    renderFlow();
    await act(async () => { fireEvent.click(screen.getByRole("button", { name: /Đăng nhập với Google/ })); });
    expect(screen.getByRole("alert")).toHaveTextContent("cần máy chủ Supabase");
    expect(window.localStorage.getItem("sync_sport_auth_session_v1")).toBeNull();
  });
});

describe("đổi tài khoản trên cùng máy", () => {
  it("xoá dữ liệu cá nhân của người trước (khảo sát, xác minh khuôn mặt)", async () => {
    const { clearOtherUsersLocalData } = await import("@/context/auth-context");
    window.localStorage.setItem("sync.onboarding.v1", "{}");
    window.localStorage.setItem("sync.face-verification.v1", "{}");
    window.localStorage.setItem("other.app", "x");
    clearOtherUsersLocalData();
    expect(window.localStorage.getItem("sync.onboarding.v1")).toBeNull();
    expect(window.localStorage.getItem("sync.face-verification.v1")).toBeNull();
    expect(window.localStorage.getItem("other.app")).toBe("x");
  });
});
