/**
 * Đăng nhập thử nghiệm (pilot) bằng SỐ ĐIỆN THOẠI + MÃ PIN, chưa cần OTP/SMS.
 *
 * Supabase chỉ gửi được OTP khi có nhà cung cấp SMS (tốn phí). Trong giai đoạn thử nghiệm với bạn bè,
 * mỗi số điện thoại được ánh xạ sang một "email nội bộ" cố định và dùng mã PIN 6 số làm mật khẩu.
 * Nhờ vậy mỗi người có đúng 1 tài khoản Supabase riêng, đăng nhập lại được trên máy khác.
 *
 * Yêu cầu trên Supabase: Authentication → Sign In / Providers → Email → TẮT "Confirm email".
 * Hạn chế: chưa xác minh người đó thật sự sở hữu số điện thoại; trước khi mở rộng cần bật OTP.
 */
import { normalizeVnPhone } from "./accounts";

export const PILOT_PHONE_EMAIL_DOMAIN = process.env.NEXT_PUBLIC_PILOT_PHONE_EMAIL_DOMAIN?.trim() || "sdt.synesis.app";

/** 0912345678 → p84912345678@sdt.synesis.app (null nếu không phải số di động VN hợp lệ) */
export function pilotPhoneEmail(phone: string): string | null {
  const local = normalizeVnPhone(phone);
  return local ? `p84${local.slice(1)}@${PILOT_PHONE_EMAIL_DOMAIN}` : null;
}

export function isPilotPhoneEmail(email: string | null | undefined): boolean {
  return !!email && email.toLowerCase().endsWith(`@${PILOT_PHONE_EMAIL_DOMAIN}`);
}

/** Số điện thoại nội địa (0xxxxxxxxx) từ email nội bộ */
export function phoneFromPilotEmail(email: string | null | undefined): string | null {
  if (!isPilotPhoneEmail(email)) return null;
  const m = /^p84(\d{9})@/.exec(email!.toLowerCase());
  return m ? `0${m[1]}` : null;
}

/** PIN đúng 6 chữ số, không phải dãy quá dễ đoán */
export function isValidPin(pin: string): boolean {
  if (!/^\d{6}$/.test(pin)) return false;
  if (/^(\d)\1{5}$/.test(pin)) return false; // 000000, 111111…
  if ("0123456789".includes(pin) || "9876543210".includes(pin)) return false; // 123456, 654321…
  return true;
}

export function pinProblemVi(pin: string): string | null {
  if (!/^\d{6}$/.test(pin)) return "Mã PIN gồm đúng 6 chữ số.";
  if (!isValidPin(pin)) return "Mã PIN quá dễ đoán (ví dụ 123456, 111111). Hãy chọn mã khác.";
  return null;
}

/** Đổi lỗi của Supabase sang câu tiếng Việt dễ hiểu */
export function signUpErrorVi(message: string): string {
  const m = message.toLowerCase();
  if (m.includes("synesis_demo_cap_reached") || m.includes("synesis_registration_limit")) {
    return "Đợt thử nghiệm đã đủ số tài khoản cho phép. Hãy nhắn quản trị viên để mở thêm.";
  }
  if (m.includes("already registered") || m.includes("already been registered") || m.includes("user_already_exists")) {
    return "Số điện thoại này đã có tài khoản. Chọn “Đăng nhập” và nhập mã PIN.";
  }
  if (m.includes("invalid login credentials")) return "Sai số điện thoại hoặc mã PIN.";
  if (m.includes("email not confirmed")) {
    return "Máy chủ đang bật xác nhận email. Quản trị viên cần tắt “Confirm email” trong Supabase.";
  }
  if (m.includes("signups not allowed") || m.includes("signup is disabled")) {
    return "Máy chủ đang tạm khoá đăng ký tài khoản mới.";
  }
  if (m.includes("rate limit") || m.includes("too many")) return "Bạn thử quá nhiều lần. Vui lòng đợi vài phút.";
  if (m.includes("password")) return "Mã PIN chưa đạt yêu cầu của máy chủ.";
  return message;
}
