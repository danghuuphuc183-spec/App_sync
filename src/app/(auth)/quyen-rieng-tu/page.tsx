import type { Metadata } from "next";
import { LegalPage } from "@/components/legal/legal-page";

export const metadata: Metadata = { title: "Chính sách quyền riêng tư · SYNESIS" };

/** Bản nháp cho giai đoạn thử nghiệm — cần luật sư rà soát trước khi phát hành chính thức */
export default function PrivacyPage() {
  return (
    <LegalPage title="Chính sách quyền riêng tư" updated="01/01/2027">
      <p>SYNESIS là ứng dụng ghép bạn tập thể thao, đang chạy thử nghiệm với một nhóm người dùng giới hạn. Chính sách này giải thích dữ liệu nào được thu thập, dùng để làm gì và quyền của bạn, theo Luật Bảo vệ dữ liệu cá nhân năm 2025 và các văn bản hướng dẫn.</p>
      <h2>1. Dữ liệu chúng tôi thu thập</h2>
      <ul>
        <li><b>Khi đăng nhập bằng Google:</b> tên, địa chỉ email và ảnh đại diện từ tài khoản Google (quyền <i>openid, email, profile</i>). Chúng tôi không đọc Gmail, danh bạ, lịch hay tệp của bạn.</li>
        <li><b>Khi đăng ký bằng số điện thoại:</b> số điện thoại, tên hiển thị và mã PIN (được máy chủ lưu dưới dạng mã hoá một chiều).</li>
        <li><b>Khảo sát cá nhân hoá:</b> giới tính, năm sinh, môn tập, giờ rảnh, khu vực, phong cách giao tiếp.</li>
        <li><b>Xác minh khuôn mặt (tự nguyện):</b> video chỉ được xử lý trên điện thoại của bạn và xoá ngay; chỉ lưu kết quả đạt/không đạt, thời điểm và phiên bản văn bản đồng ý.</li>
        <li><b>Vị trí (nếu bạn cho phép):</b> dùng để gợi ý bạn tập và địa điểm gần bạn.</li>
      </ul>
      <h2>2. Mục đích sử dụng</h2>
      <ul>
        <li>Tạo và bảo vệ tài khoản của bạn; ghép bạn tập phù hợp; giữ an toàn khi gặp mặt ngoài đời.</li>
        <li>Đánh giá kết quả thử nghiệm sản phẩm (số liệu tổng hợp, không định danh).</li>
        <li>Chúng tôi <b>không bán</b> dữ liệu và <b>không dùng</b> dữ liệu Google của bạn cho quảng cáo.</li>
      </ul>
      <h2>3. Lưu trữ và bên xử lý</h2>
      <p>Tài khoản được lưu trên Supabase (máy chủ khu vực Đông Nam Á); trang web được lưu trữ tại Hostinger. Dữ liệu thử nghiệm được lưu tối đa đến khi kết thúc đợt thử nghiệm hoặc khi bạn yêu cầu xoá, tuỳ điều kiện nào đến trước.</p>
      <h2>4. Quyền của bạn</h2>
      <ul>
        <li>Được biết, truy cập, chỉnh sửa dữ liệu của mình.</li>
        <li>Rút lại đồng ý (ví dụ xác minh khuôn mặt) và yêu cầu xoá tài khoản, dữ liệu bất cứ lúc nào.</li>
        <li>Phản đối, hạn chế xử lý; khiếu nại tới cơ quan có thẩm quyền.</li>
      </ul>
      <h2>5. Trẻ em</h2>
      <p>SYNESIS dành cho người từ 18 tuổi trở lên.</p>
      <h2>6. Liên hệ</h2>
      <p>Gửi yêu cầu qua mục Hỗ trợ trong ứng dụng hoặc trực tiếp cho nhóm phát triển SYNESIS. Chúng tôi phản hồi trong vòng 72 giờ.</p>
    </LegalPage>
  );
}
