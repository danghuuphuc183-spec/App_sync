# Báo cáo: Đối chiếu cơ cấu chi phí Đề án SV9 với code app Synesis

*Ngày lập: 18/12/2026 · Phạm vi: toàn bộ `src/`, `supabase/`, `docs/` trên nhánh hiện tại (khoảng 41.600 dòng code, không tính test).*
*Quy đổi giả định: 1 USD ≈ 26.000đ. Những số có ghi "giả định" là ước tính để minh hoạ, cần thay bằng báo giá thật.*

---

## 1. Kết luận nhanh

| Hạng mục | Đề án SV9 | Đánh giá so với app | Mức độ |
|---|---|---|---|
| Hạ tầng kỹ thuật Năm 1 (35tr, tối thiểu 24tr) | Supabase Pro, AWS, SMS eSMS/VNPT, Mapbox, Apple, Google Play | **Tổng tiền gần đúng, nhưng danh mục chưa khớp với code.** App không dùng Mapbox, chưa có app native, còn thiếu vài khoản trả phí (bản đồ, tìm địa điểm, thời tiết, email, lưu ảnh/video) | Trung bình |
| Tiếp thị, sự kiện, vận hành | 75tr / 250tr / 650tr | **Chưa tính chi phí quà đổi EXP (hiện vật Synesis), Cashback 100k và quỹ thưởng Xu.** Riêng các khoản này có thể vượt cả OPEX Năm 1 | **Cao** |
| Nhân sự | 85tr (4 người bán thời gian) → 850tr (12 người) | Năm 1 tạm chấp nhận nếu là nhóm sáng lập sinh viên. Năm 3 bình quân ~5,9tr/người/tháng là **thấp hơn nhiều so với lương lập trình viên** ở TP.HCM | Cao (Năm 3) |
| Doanh thu, dòng tiền | (không có trong phần chi phí) | **Code hiện chưa thu được đồng hoa hồng nào**: mã QR chuyển 100% tiền cho đối tác; tỷ lệ phí ở 2 file mâu thuẫn nhau; đơn hàng chỉ lưu trong bộ nhớ | **Rất cao** |

**Tóm lại:** con số hạ tầng Năm 1 hợp lý về độ lớn. Rủi ro lớn nằm ở chỗ khác: (1) chi phí phần thưởng chưa có trong ngân sách, (2) cơ chế thu hoa hồng trong code chưa hoạt động, (3) lương Năm 3 thấp hơn thị trường.

---

## 2. Đối chiếu từng khoản hạ tầng với code

| Khoản trong Đề án | App thực tế dùng gì (bằng chứng trong code) | Nhận xét |
|---|---|---|
| **Supabase Pro ~650.000đ/tháng** | Có dùng: Auth (Google + OTP qua SĐT), bảng `synesis_profiles` (`src/context/auth-context.tsx`, `supabase/migrations/`) | Đúng giá gói Pro (25 USD). Hiện mới có 1 bảng hồ sơ, còn lại (kèo, chat, CLB, nhật ký tập) đang lưu `localStorage` ở 19 file. Khi đưa lên server, cần thêm Realtime (chat kèo), Storage (ảnh bài đăng, reels). Gói Pro có hạn mức sẵn, **video reels là thứ dễ vượt hạn mức dung lượng/băng thông nhất** |
| **AWS Cloud** | Code **không** dùng AWS. App là Next.js có API routes (`src/app/api/*`), cần nơi chạy server (Vercel, AWS hoặc VPS) | Nên ghi rõ AWS dùng để làm gì (chạy web? lưu video? CDN?). Nếu chỉ để chạy web thì Vercel/VPS rẻ và đơn giản hơn |
| **SMS OTP eSMS/VNPT 380đ/SMS** | Có: `supabase.auth.verifyOtp({ type: "sms" })`; bắt buộc có Cloudflare Turnstile (miễn phí) | Supabase **không có sẵn** kết nối eSMS/VNPT, phải tự viết "Send SMS Hook" (tốn công dev). Cần hỏi giá SMS **brandname OTP** (thường khác giá SMS thường) và phí đăng ký brandname với nhà mạng. Đăng nhập Google giúp giảm số SMS |
| **Mapbox miễn phí 50.000 lượt/tháng** | **Không dùng Mapbox.** Bản đồ là Leaflet, lấy ảnh bản đồ trực tiếp từ `mt1.google.com` (`src/components/map/interactive-route-map.tsx:242`) | Lấy ảnh bản đồ Google kiểu này **không được phép khi chạy thương mại**. Phải chuyển sang Mapbox/Google Maps Platform có hợp đồng. Khi đó con số 50.000 lượt mới có ý nghĩa, và cần dự trù phí khi vượt hạn mức |
| *(Chưa có trong Đề án)* Tìm địa điểm | D34: sẽ dùng Google Places API (`src/features/keo/place-search.ts`) | Places API tính phí theo lượt tìm. Cần thêm dòng chi phí |
| *(Chưa có)* Thời tiết | Open-Meteo (`src/features/keo/use-weather.ts`) | Gói miễn phí của Open-Meteo chỉ cho mục đích phi thương mại. Khi kinh doanh phải mua gói trả phí |
| *(Chưa có)* Email | Chưa có | Supabase chỉ có SMTP thử nghiệm giới hạn, cần dịch vụ email riêng |
| **Apple 99 USD/năm, Google Play 25 USD** | **Chưa có app native.** D2: "Web App responsive, PWA" | Năm 1 **chưa cần** 2 khoản này. Nếu muốn lên store, chi phí thật là công làm app (React Native/Capacitor), cao hơn nhiều so với 99 USD |
| *(Chưa có)* Cổng thanh toán | payOS, code giả định phí 1% (`src/features/payment/payos-client.ts`) | Cần báo giá payOS thật. Cần đăng ký doanh nghiệp mới mở được cổng |
| *(Chưa có)* eKYC HLV | D37: duyệt HLV bằng eKYC CCCD | eKYC tính phí theo lượt kiểm tra |

**Kiểm tra mức tối thiểu 24 triệu:** Supabase 7,8tr + Apple 2,6tr + Google 0,65tr ≈ 11tr; còn ~13tr cho máy chủ web, tên miền, SMS. **Con số 24 triệu là khả thi** nếu bỏ Apple/Google Năm 1 và dùng phần đó cho bản đồ có bản quyền, email và thời tiết.

---

## 3. Những chi phí lớn mà Đề án chưa tính

### 3.1. Phần thưởng đổi EXP (rủi ro lớn nhất)
Theo code:
- `src/features/streak/streak.ts`: +100 EXP/buổi (tối đa 3 buổi/tuần) +50 EXP chuỗi tuần +50 EXP tập đôi/host → **tối đa ~400 EXP/tuần**.
- `src/features/rewards/rewards.data.ts`: **1.000 EXP = Bình nước Synesis**, 1.500 = Áo tập, 2.200 = Balo, 3.000 = Combo; 600 EXP = buổi InBody miễn phí (250k).

→ Người tập đều đặn có thể đổi **1 bình nước sau khoảng 2,5 tuần**.

*Ví dụ minh hoạ (giả định):* 1.000 người dùng tích cực, 20% đổi hiện vật mỗi tháng, mỗi món ~70k + 30k phí ship = **~20 triệu/tháng ≈ 240 triệu/năm**, cao hơn toàn bộ OPEX Năm 1 (195tr).

Ngoài ra còn: **Cashback 100k** cho người chụp hoá đơn phòng tập (D37) và **quỹ thưởng Xu** tối đa 30 Xu/người/tháng (D29).

**Đề xuất:** voucher do đối tác tài trợ (không tốn tiền); hiện vật thì đặt ngân sách tháng + giới hạn số lượng, hoặc nâng ngưỡng EXP (ví dụ bình nước ≥ 3.000 EXP); thêm dòng "Chi phí phần thưởng" riêng trong Đề án.

### 3.2. Pháp lý và vận hành
Đăng ký doanh nghiệp (cần cho payOS và hợp đồng đối tác), tư vấn luật về NĐ 52/2024 và Luật Bảo vệ dữ liệu cá nhân (tài liệu `PROJECT_CONTEXT.md` mục 7 ghi rõ "cần luật sư xác nhận trước khi ra mắt"), kế toán/thuế.

### 3.3. Nhân sự Năm 3
850tr / 12 người / 12 tháng ≈ **5,9tr/người/tháng**. App có ~41.600 dòng code và sẽ thêm backend thật, realtime, thanh toán. Ít nhất 2–3 lập trình viên toàn thời gian, mỗi người cần mức lương thị trường cao hơn nhiều so với 5,9tr. Nên tách bảng lương theo vị trí (dev, sale B2B, CSKH, marketing) thay vì chia đều.

---

## 4. App kiếm tiền như thế nào (theo code)

App **không** thu phí người tập, **không** quảng cáo, **không** thu tiền cọc hay tiền phạt (D37: phạt chỉ bằng điểm UT). Doanh thu đến từ **hoa hồng trên giao dịch** với đối tác:

| Nguồn thu | Tỷ lệ trong `payos-client.ts` | Ví dụ giá trong app | Synesis nhận / giao dịch |
|---|---|---|---|
| Khoá PT 10 buổi (học viên mới) | 18% | 3,6–4tr (`coaching.data.ts`) | ~650–720k |
| PT tái ký | 8% | 4tr | ~320k |
| Vé trải nghiệm / thẻ gym 1–3 tháng | 30% | *(chưa có dữ liệu giá)* | — |
| Thẻ gym 6 tháng / 12 tháng | 20% / 15% (trần 800k) | — | — |
| Phí CLB, vé sự kiện | 3% (đã gồm 1–1,5% phí cổng) | — | thực thu ~1,5–2% |
| Quỹ phạt CLB, ủng hộ | 0% | — | 0 |
| Nhãn hàng (brand_partner) | Chưa có giao diện, chưa có dòng tiền | — | — |

**Nhận xét:**
- Doanh thu thật nằm ở **HLV và phòng gym**. Phí CLB 3% gần như không đáng kể (CLB 50 người × 100k/tháng → Synesis nhận ~100k/tháng).
- 30% hoa hồng thẻ gym là mức cao, khó đàm phán khi chưa có lượng khách lớn. Nên có phương án dự phòng 10–15%.
- **Không có doanh thu định kỳ** (ví dụ gói Club OS trả phí hàng tháng). D18 có nhắc "tạo thuê bao" nhưng code chưa có giá gói.

### Điểm hoà vốn Năm 1 (minh hoạ)
OPEX Năm 1 = 195tr. Nếu chỉ dựa vào khoá PT 10 buổi (~680k/khoá sau phí cổng): cần **~290 khoá/năm ≈ 24 khoá/tháng**. Nếu chỉ dựa vào thẻ gym 1 tháng (giả định 500k × 30% = 150k): cần **~1.300 thẻ/năm**. Với app mới ra mắt quanh cụm trường đại học, Năm 1 **khó tự nuôi được chi phí**. Cần vốn ban đầu đủ cho ít nhất 12–18 tháng (~16tr/tháng ở Năm 1) cộng quỹ dự phòng.

---

## 5. Rủi ro dòng tiền trong code (cần sửa trước khi nhận tiền thật)

1. **Synesis không nhận được hoa hồng.** `createSplitPaymentOrder` tạo mã VietQR chuyển **toàn bộ số tiền** vào tài khoản đối tác. Phần hoa hồng chỉ được *tính ra* để hiển thị, không có bước chuyển tiền về Synesis. Muốn thu được phải (a) tiền vào tài khoản Synesis trước rồi chi trả lại cho đối tác (cần xem kỹ quy định giữ tiền hộ theo NĐ 52/2024), hoặc (b) đối tác nhận trực tiếp, cuối tháng Synesis xuất hoá đơn hoa hồng → có **rủi ro công nợ** (đối tác chậm trả, "ém khách").
2. **Tỷ lệ phí mâu thuẫn:** `src/features/clubs/payments.ts` ghi CLB 5% / vé 5% / HLV 8%; `src/features/payment/payos-client.ts` ghi CLB 3% / HLV 18% / 8%; D37 ghi HLV 15–20%. Cần chốt một bảng phí và dùng một file cấu hình.
3. **Ai trả phí cổng 1%?** Trong `calculateSplitPayment`, phần đối tác nhận = tổng − hoa hồng, phí cổng không trừ vào ai → thực tế sẽ ăn vào hoa hồng của Synesis.
4. **Đơn hàng lưu trong bộ nhớ máy chủ** (`globalThis` Map): khởi động lại máy chủ là mất toàn bộ đơn, không đối soát được.
5. **Bảo mật thanh toán:** webhook chỉ kiểm chữ ký khi payload *có* chữ ký (`!isSandbox && payload.signature`) → gửi payload không chữ ký vẫn được đánh dấu "đã thanh toán". Endpoint `/api/payment/simulate-transfer` cho phép bất kỳ ai đánh dấu đơn đã trả. Hai lỗ hổng này phải đóng trước khi chạy thật.

---

## 6. Đề xuất chỉnh Đề án SV9

1. **Hạ tầng Năm 1:** giữ ~35tr nhưng đổi danh mục: bỏ Apple/Google (app là PWA), thêm bản đồ có bản quyền, Places API, thời tiết thương mại, email, máy chủ web, tên miền. Ghi chú SMS là brandname OTP và chi phí tự tích hợp.
2. **Thêm dòng "Chi phí phần thưởng & khuyến khích"** (hiện vật, Cashback, Xu) có trần ngân sách theo tháng.
3. **Thêm dòng "Pháp lý & thành lập doanh nghiệp"** cho Năm 1.
4. **Nhân sự Năm 2–3:** tách theo vị trí, dùng mức lương thị trường cho dev.
5. **Bổ sung kế hoạch doanh thu** đi kèm OPEX: số HLV/phòng gym đối tác mục tiêu, số giao dịch/tháng, tỷ lệ hoa hồng có phương án thấp; thêm một nguồn thu định kỳ (gói Club OS trả phí).
6. **Dòng tiền:** chọn rõ mô hình thu hoa hồng (giữ hộ hay xuất hoá đơn sau) và dự trù vốn lưu động cho công nợ đối tác 30–60 ngày.
