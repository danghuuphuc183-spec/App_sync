# Data story Synesis: chi phí, hoàn vốn, doanh thu, ROI/ROE

> Nguồn số liệu: `docs/Synesis_PL_OPEX_Model.xlsx`. Mô hình 5 năm, 20 quý (Q1-2027 → Q4-2031), 3.833 công thức, 0 lỗi.
> Sheet liên quan: `Data_story`, `Phan_bien`, `Hoa_von`, `ROI_ROE`, `Do_nhay`.
> Đơn vị: triệu VNĐ, trừ khi ghi khác. Lập ngày 21/12/2026.

---

## Màn 1: Bối cảnh

Synesis ghép bạn tập thể thao cho sinh viên theo giờ, loại buổi và bán kính 3 km, có ràng buộc bằng Điểm Uy tín. Synesis thu tiền qua hoa hồng khi người dùng mua gói huấn luyện viên (HLV), thẻ gym, phí câu lạc bộ (CLB) và vé sự kiện. Kịch bản cơ sở giả định Synesis có **262.000 người dùng đăng ký** sau 5 năm, MAU bình quân năm 5 là 91.600.

## Màn 2: Câu hỏi 1. Chi phí vận hành chính ban đầu là gì?

| Năm 1 (2027) | Triệu VNĐ | Tỷ trọng |
|---|---:|---:|
| **Nhân sự** (lương thị trường + BHXH 21,5% + lương tháng 13) | 1.651 | **67%** |
| Thuê ngoài & hành chính (pháp lý, kế toán, khởi tạo, dự phòng) | ~450 | 18% |
| Marketing + quà đổi EXP + cashback | ~300 | 12% |
| Hạ tầng cloud (Supabase, Vercel, Mapbox, SMS, eKYC) | 61 | **2%** |
| **Tổng chi phí Năm 1** | **2.492** | |
| Riêng chi phí phải có **trước khi launch** (thành lập công ty, pháp lý dữ liệu, tài khoản store, thiết bị) | 231 | |

**Insight:** hạ tầng chỉ tốn khoảng 2.700đ/MAU/tháng ở năm 1 và giảm còn khoảng 900đ ở năm 5. **Chi phí thật là con người**, không phải máy chủ.

**Phản biện:** Đề án SV9 ghi 195 triệu cho năm 1, vì sao mô hình cao gấp khoảng 12 lần?

**Trả lời:** Đề án tính 85 triệu/năm cho nhân sự, tức khoảng 1,8 triệu/người/tháng cho 4 người. Mức đó thấp hơn nhiều so với tin tuyển dụng thực tế (React Native 15–25 triệu/tháng) và chưa tính BHXH. Nếu đội sáng lập chấp nhận lương 50% kèm cổ phần (kịch bản S3), chi phí năm 1 giảm còn **1.535 triệu**. Con số này vẫn gấp 8 lần đề án.

## Màn 3: Câu hỏi 3. Doanh thu đến từ đâu?

Doanh thu năm 5 là **8.532 triệu**, từ tổng giá trị giao dịch (GMV) qua cổng thanh toán là 91.420 triệu. Tỷ lệ Synesis giữ lại trên GMV (take rate) khoảng 8%.

| Nguồn (năm 5) | Triệu | Tỷ trọng | Cơ chế (lấy từ code `payos-client.ts`) |
|---|---:|---:|---|
| Hoa hồng HLV | 3.133 | 37% | 18% học viên mới / 8% tái ký |
| Hoa hồng gym | 2.198 | 26% | 30/20/15%, bình quân 20% |
| Phí CLB + vé sự kiện | 1.786 | 21% | 3% |
| Tài trợ nhãn hàng | 1.050 | 12% | Giả định của BD |
| Club OS Pro (gói đề xuất mới) | 365 | 4% | 199k/CLB/tháng × 10% CLB |

**Phản biện:** 1,5% MAU mua gói PT mỗi quý có lạc quan quá không?

**Trả lời:** Quy ra con số dễ kiểm chứng: một CLB 60 người thì mỗi quý có khoảng 1 người mua gói PT và khoảng 1 người mua thẻ gym. Hệ số phủ đối tác chỉ đạt 100% từ năm 3. Đây vẫn là giả định yếu nhất, nên **phải chạy pilot 3 tháng với 1–2 phòng gym** để đo tỷ lệ thật trước khi gọi vốn.

**Rủi ro:** 62% doanh thu phụ thuộc HLV và gym. Đối tác có thể "ém khách" để giao dịch ngoài app. Code đã có cashback 100k và mức hoa hồng tái ký thấp hơn để hạn chế việc này.

> ⚠ Code hiện tại **chưa thu được hoa hồng**: QR chuyển 100% tiền cho đối tác. Phải sửa luồng thanh toán trước khi bất kỳ dòng doanh thu nào ở trên thành hiện thực.

## Màn 4: Câu hỏi 2. Khi nào hoàn vốn?

| Chỉ tiêu (kịch bản cơ sở S0) | Kết quả |
|---|---|
| Quý đầu tiên EBITDA dương | **Chưa có trong 5 năm** |
| EBITDA từng năm | −2.393 / −3.443 / −4.510 / −3.798 / −3.202 |
| EBITDA quý cuối (Q4-2031) | −641, cải thiện khoảng 113 triệu mỗi quý |
| Ngoại suy theo xu hướng: hoà vốn EBITDA | **khoảng Q2-2033** |
| Vốn đã đốt đến hết năm 5 | **17.462** |
| Thời gian thu hồi số vốn này (biên lãi 15%, doanh thu giữ ở mức năm 5) | khoảng 13,6 năm, **không hấp dẫn** |
| MAU cần để hoà vốn ở Q4-2027 so với thực tế | 153.000 so với 3.600 (thiếu 42 lần) |
| LTV/CAC năm 5 | 3,1x, đạt mức tối thiểu 3x của ngành |

Mô hình chạy lại toàn bộ 9 kịch bản (sheet `Do_nhay`):

| Kịch bản | DT năm 5 | EBITDA năm 5 | Vốn cần | EBITDA dương từ |
|---|---:|---:|---:|---|
| S0 Cơ sở | 8.532 | −3.202 | 17.462 | Chưa trong 5 năm |
| S1 Users × 0,6 | 5.539 | −4.200 | 19.014 | Chưa trong 5 năm |
| S2 Users × 1,5 | 12.273 | −1.989 | 15.568 | Chưa trong 5 năm |
| **S3 Tinh gọn** (lương năm 1 = 50%, không coworking, giữ đội ngũ ở mức cuối năm 2) | 8.532 | −579 | 10.334 | Q4-2031 |
| S3a = S3 + Club OS Pro 25% × 299k | 9.537 | +426 | 8.776 | Q2-2031 |
| S3b = S3 + tỷ lệ mua HLV 2,5% | 10.620 | +1.261 | 7.791 | Q1-2031 |
| S3c = S3 + đối tác chịu phí cổng 1% | 8.532 | +336 | 8.883 | Q2-2031 |
| **S4 = S3 + cả 3 đòn bẩy** | 11.625 | **+3.319** | **6.163** | **Q2-2030** |
| S5 = S4 + users × 1,5 | 16.913 | +6.482 | 5.123 | Q4-2029 |

**Insight chính, cũng là luận điểm mạnh nhất khi bị phản biện:**

1. **Tăng 50% user vẫn không cứu được kế hoạch gốc** (S2 vẫn lỗ). Thời điểm hoà vốn do **chi phí cố định** quyết định, không phải do số user.
2. Riêng việc tinh gọn đội ngũ đã giảm 7,1 tỷ vốn cần (từ 17,5 xuống 10,3 tỷ).
3. Mỗi đòn bẩy doanh thu đều đẩy EBITDA năm 5 sang dương. Chuyển phí cổng cho đối tác chịu (1% GMV) tiết kiệm khoảng 0,9 tỷ/năm mà gần như không tốn gì: đây là nội dung đàm phán của BD.
4. Kết hợp cả ba (S4): **hoà vốn EBITDA ở Q2-2030**, năm 4 có lãi 383 triệu, năm 5 lãi 3,3 tỷ.

## Màn 5: Câu hỏi 4. ROI và ROE

**Công thức dùng trong mô hình:**
- ROI = Lợi nhuận ròng lũy kế / Vốn đầu tư lũy kế.
- ROE = Lợi nhuận ròng năm / Vốn chủ sở hữu bình quân năm.
- Vốn đầu tư = vốn góp theo kế hoạch (1,9 tỷ) + vốn bổ sung tối thiểu để quỹ tiền không bao giờ âm.

| | S0 Cơ sở | S4 Tinh gọn + đòn bẩy | S5 S4 + tăng trưởng |
|---|---:|---:|---:|
| ROI kế toán 5 năm | **−100%** | −37% | **+61%** |
| ROE năm 5 | n/a (vốn chủ ≈ 0) | 148% | 113% |
| ROI nhà đầu tư nếu bán công ty ở năm 5 với định giá 3x doanh thu | +47% | +466% | +890% |
| Bội số định giá cần để nhà đầu tư hoà vốn | 2,0x | 0,5x | 0,3x |

ROE theo năm của S0: −16% / −28% / −49% / −75% / n/a.

**Cách đọc:**
- ROI kế toán S0 = −100% không có nghĩa là "tính sai". Theo định nghĩa, vốn cần huy động bằng đúng số lỗ lũy kế, nên nếu dừng ở năm 5 mà không bán được công ty thì mất toàn bộ vốn.
- ROE năm 5 ở S4/S5 trên 100% vì vốn chủ còn lại rất mỏng sau 3 năm lỗ. Con số này **không nên khoe**. Dùng ROI và bội số định giá để thuyết phục sẽ trung thực hơn.
- Startup giai đoạn đầu được định giá theo tăng trưởng, không theo lãi kế toán. Tuy vậy, **bội số 3x là giả định**. Phải dẫn được các thương vụ marketplace thể thao/fitness tương tự trước khi đưa cho nhà đầu tư.

## Vì sao các con số này thực tế?

Mô hình dùng ba cách kiểm chứng chéo (triangulation):

| Loại số | Ví dụ | Cách kiểm chứng | Độ tin cậy |
|---|---|---|---|
| 1. Giá có nguồn chính thức | Supabase 25 USD, Apple 99 USD, Mapbox 2 USD/1.000 lượt tải bản đồ, SMS 380đ | Link trang giá ở sheet `Bang_gia` | Cao |
| 2. Tỷ lệ lấy từ code app | Hoa hồng 18%/8%, gym 30/20/15%, cashback 100k | `payos-client.ts`, quyết định D37 | Cao, nhưng code đang có 3 bảng phí mâu thuẫn |
| 3. Giả định hành vi | MAU, tỷ lệ mua gói PT, số CLB | Quy đổi thành con số cụ thể (1 người/CLB/quý) và chạy độ nhạy | **Trung bình: cần pilot** |

Kết luận về **cấu trúc chi phí** đứng vững dù dự báo user sai 40–50%: nhân sự chiếm khoảng 2/3 chi phí và hạ tầng không đáng kể. Phần **dự báo doanh thu** thì cần dữ liệu pilot thật mới đủ tin cậy.

## Đề xuất

1. **Sửa luồng thanh toán** để thu được hoa hồng, kiểm tra chữ ký webhook, khoá `simulate-transfer`. Đây là điều kiện tiên quyết để có doanh thu.
2. **Pilot 3 tháng** với 2 phòng gym và 5 HLV để đo tỷ lệ mua thật, thay giả định 1,5% / 2%.
3. **Tinh gọn đội ngũ** (S3): lương 50% kèm cổ phần năm đầu, chỉ tăng người khi đạt mốc MAU.
4. **Đàm phán phí**: đối tác chịu phí cổng 1%; bán Club OS Pro 299k cho CLB để có doanh thu định kỳ.
5. **Gọi vốn theo mốc**: khoảng 6,2 tỷ trong 3 năm theo S4, thay vì 17,5 tỷ theo kế hoạch gốc.
