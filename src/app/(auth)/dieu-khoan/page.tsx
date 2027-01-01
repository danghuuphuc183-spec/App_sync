import type { Metadata } from "next";
import { LegalPage } from "@/components/legal/legal-page";

export const metadata: Metadata = { title: "Điều khoản sử dụng · SYNESIS" };

/** Bản nháp cho giai đoạn thử nghiệm — cần luật sư rà soát trước khi phát hành chính thức */
export default function TermsPage() {
  return (
    <LegalPage title="Điều khoản sử dụng" updated="01/01/2027">
      <p>Đây là phiên bản thử nghiệm của SYNESIS, dành cho nhóm người dùng được mời. Tính năng và dữ liệu có thể thay đổi hoặc được đặt lại trong quá trình thử nghiệm.</p>
      <h2>1. Tài khoản</h2>
      <ul>
        <li>Bạn phải từ 18 tuổi trở lên và dùng thông tin thật của chính mình.</li>
        <li>Mỗi người một tài khoản; không đăng ký hộ hoặc dùng số điện thoại của người khác.</li>
        <li>Bạn tự giữ bí mật mã PIN. Bản thử nghiệm chưa xác minh OTP số điện thoại.</li>
      </ul>
      <h2>2. An toàn khi gặp mặt</h2>
      <ul>
        <li>Hẹn ở nơi công cộng, báo lịch cho người thân; SYNESIS không chịu trách nhiệm cho hành vi của người dùng ngoài đời.</li>
        <li>Tôn trọng quy tắc cộng đồng: đúng giờ, không quấy rối, không phân biệt đối xử.</li>
      </ul>
      <h2>3. Nội dung bị cấm</h2>
      <p>Lừa đảo, quấy rối, nội dung khiêu dâm, bạo lực, thông tin sai lệch, mạo danh. Tài khoản vi phạm có thể bị khoá.</p>
      <h2>4. Giới hạn trách nhiệm</h2>
      <p>Ứng dụng được cung cấp “như hiện có” trong thời gian thử nghiệm. Hãy tự cân nhắc sức khoẻ trước khi tập luyện.</p>
      <h2>5. Dữ liệu cá nhân</h2>
      <p>Xem <a className="underline" href="/quyen-rieng-tu">Chính sách quyền riêng tư</a>.</p>
    </LegalPage>
  );
}
