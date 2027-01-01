# Khảo sát thời gian hoàn vốn, chi phí theo quý của công ty công nghệ và đánh giá rủi ro Synesis

> Lập ngày 21/12/2026. Số liệu Synesis lấy từ `docs/Synesis_PL_OPEX_Model.xlsx`.
> Tỷ giá quy đổi: 26.000 VNĐ/USD.
> **Lưu ý phương pháp:** các công ty tư nhân không công bố báo cáo tài chính, nên nhiều số liệu đến từ báo chí hoặc từ chính công ty. Mỗi số đều ghi nguồn và mức độ tin cậy. Đây là khảo sát tài liệu (desk research), không phải số liệu kiểm toán.

---

## Phần 1. Thời gian hoàn vốn của công ty công nghệ

### 1.1 Hai khái niệm cần tách riêng

| Khái niệm | Nghĩa | Dùng cho ai |
|---|---|---|
| **Thời gian tới hoà vốn hoạt động** (EBITDA ≥ 0) | Doanh thu đủ trả chi phí hằng tháng | Nhà sáng lập, để biết khi nào ngừng đốt tiền |
| **Thời gian hoàn vốn đầu tư** (lãi lũy kế ≥ vốn đã bỏ vào) | Lấy lại toàn bộ số tiền đã đốt | Ngân hàng, doanh nghiệp truyền thống |
| **Thời gian tới thoái vốn** (bán công ty hoặc IPO) | Nhà đầu tư thu tiền qua giá trị công ty | Quỹ đầu tư mạo hiểm (VC) |

Startup công nghệ gần như **không bao giờ hoàn vốn theo nghĩa thứ hai** trong 5 năm đầu. Nhà đầu tư VC thu hồi vốn chủ yếu qua thoái vốn. Carta, nền tảng quản lý cổ phần cho startup, tóm lại là *"ngay cả khi startup thành công, nó vẫn mất khoảng một thập kỷ"* ([Carta](https://carta.com/data/linkedin-startup-decade-timeline-funding-milestones/)).

### 1.2 Mặt bằng chung

| Chỉ số | Giá trị | Nguồn | Tin cậy |
|---|---|---|---|
| Thời gian trung vị từ vòng hạt giống (Seed) đến Series A (Mỹ) | 1,9 năm (Q4-2025); 2,1 năm (2024) | [Carta](https://carta.com/data/linkedin-time-between-rounds-lengthened-2025/), [Carta 2024](https://carta.com/data/linkedin-founders-time-between-rounds-2024/) | Cao |
| Tỷ lệ startup Seed lên được Series A | khoảng 50% | [Carta](https://carta.com/data/linkedin-seed-to-series-a-coin-flip-timing/) | Cao |
| Vốn Seed nay phải đủ dùng khoảng 3 năm | 3.365 startup | [SaaStr dẫn Carta](https://www.saastr.com/your-seed-round-now-needs-to-last-3-years-what-3365-startups-tell-us-about-the-new-series-a-timeline) | Trung bình |
| Startup đóng cửa vì hết tiền | 70% (431 startup có vốn VC, từ 2023) | [CB Insights](https://www.cbinsights.com/research/startup-failure-reasons-top/) | Trung bình (trích lại) |
| **Việt Nam:** tỷ lệ còn hoạt động sau 3 năm / 5 năm | khoảng 20% / 3–5% | [vnbusiness dẫn Bộ KH&CN](https://vnbusiness.vn/vi-sao-startup-viet-de-dut-ganh-giua-duong.html) | Trung bình |
| **Việt Nam:** tỷ lệ gọi vốn thành công | khoảng 29,5% | [VCCI](https://www.vcci.com.vn/tin-tuc/10-nam-4000-startup-nhung-chi-co-4-ky-lan-tang-toc-cach-nao) | Trung bình |
| **Việt Nam:** vốn thiên thần / tổng vốn | 7–10% (Singapore 25–35%) | VCCI (như trên) | Trung bình |
| **Việt Nam:** tổng vốn đầu tư vào startup năm 2024 | 494 triệu USD, 68 thương vụ (giảm 8%) | [VIR](https://vir.com.vn/vietnam-startup-funding-enters-a-period-of-capital-reset-145899.html) | Cao |

### 1.3 Các công ty cùng mô hình hoặc gần với Synesis

Tiêu chí chọn: sàn kết nối thể thao/fitness, ứng dụng cộng đồng vận động, hoặc siêu ứng dụng ở Đông Nam Á.

| Công ty | Mô hình | Thành lập | Mốc có lãi | Số năm tới khi có lãi | Nguồn | Tin cậy |
|---|---|---|---|---|---|---|
| **Strava** | Mạng xã hội vận động, thu phí thuê bao | 2009 | CEO nói có lãi 2020–2021; có nguồn ghi thêm các năm 2016, 2018 | **7–11 năm** | [Bloomberg](https://www.bloombergquint.com/amp/businessweek/strava-takes-on-peloton-pton-with-fitness-following-that-s-staying-loyal), [HBS Digital](https://d3.harvard.edu/platform-digit/submission/strava-striding-for-kudos-and-connection/) | Trung bình (lời CEO) |
| **ClassPass** | Sàn đặt lớp tập, gần Synesis nhất | 2013 | 2015 lỗ tới 7,2 triệu USD/tháng; 2016–2017 đổi mô hình, hết lỗ trên từng khách; chưa thấy công bố lãi ròng | **> 4 năm** mới có lãi trên từng giao dịch | [Fast Company](https://www.fastcompany.com/3061728/is-the-classpass-model-sustainable), [Fortune](https://fortune.com/2017/05/05/classpass-funding/) | Trung bình |
| **Mindbody** | Phần mềm quản lý gym/studio | 2001 | Vẫn lỗ ròng năm 2018 (quý 2: −16,9 triệu USD) khi bán cho Vista với giá 1,9 tỷ USD | **> 17 năm vẫn lỗ** theo chuẩn kế toán GAAP | [SEC 8-K](https://www.sec.gov/Archives/edgar/data/0001458962/000145896218000007/a2018-q2_exhibit991.htm), [CFO.com](https://www.cfo.com/news/mindbody-to-be-sold-to-vista-equity-for-19b/658308/) | **Cao** (hồ sơ SEC) |
| **Meetup** | Cộng đồng gặp mặt theo sở thích, gần Synesis | 2002 | Tháng 2/2020: "tháng có lãi đầu tiên trong 5 năm"; bị bán với giá chỉ bằng một phần nhỏ giá mua | **18 năm**, lãi không bền | [Fortune](https://fortune.com/2020/03/30/softbank-wework-meetup-alleycorp-acquisition/) | Trung bình |
| **Playtomic** | Ứng dụng đặt sân padel/tennis | 2017 | EBITDA âm 2017–2020; hiện tự công bố "tăng trưởng có lãi" | **khoảng 5–7 năm** | [Preqin](https://www.preqin.com/data/profile/asset/playtomic-s-l-/261425), [Fitt Insider](https://insider.fitt.co/press-release/playtomic-raises-over-e5-1-million-thanks-to-the-support-of-its-community/) | Thấp–Trung bình |
| **Uber** | Sàn gọi xe | 2009 | Lãi hoạt động cả năm đầu tiên vào 2023 (1,1 tỷ USD) | **14 năm** | [City AM](https://www.cityam.com/uber-reports-first-ever-full-year-operating-profit-as-chief-hails-an-inflection-point/) | Cao |
| **Grab** | Siêu ứng dụng Đông Nam Á | 2012 | EBITDA điều chỉnh dương cả năm 2024; lãi ròng cả năm 2025 | **12–13 năm** | [SEC 6-K](https://www.sec.gov/Archives/edgar/data/1855612/000185561225000004/exhibit991-earningsrelease.htm), [Inside Retail](https://insideretail.asia/2026/02/12/record-q4-leads-grab-to-first-full-year-profit/) | **Cao** |
| **MoMo** | Ví điện tử Việt Nam | 2007 | Lãi ròng lần đầu năm 2024 (347,5 tỷ đồng) | **khoảng 17 năm** (tính từ 2007) | [VietnamFinance](https://vietnamfinance.vn/ky-lan-cong-nghe-momo-lan-dau-bao-lai-trong-nam-2024-d126492.html) | Trung bình |
| **Tiki** | Thương mại điện tử Việt Nam | 2010 | Lỗ lũy kế 1.800 tỷ đến 2019; lỗ khoảng 83 triệu USD năm 2023 | **> 13 năm vẫn lỗ** | [Báo Đầu tư](https://baodautu.vn/startup-cong-nghe-lo-nhieu-dinh-gia-cang-cao-d45730.html) | Trung bình |

**Kết luận phần 1:**
- Sàn tiêu dùng và cộng đồng thể thao **thường mất 7–14 năm** mới có lãi. Các trường hợp nhanh nhất cũng mất khoảng 5–7 năm (Playtomic, Strava).
- Hoàn vốn theo kế toán (lãi lũy kế bù hết vốn đã đốt) gần như không xảy ra trong 10 năm đầu. Nhà đầu tư thu tiền qua bán công ty hoặc IPO.
- Ở Việt Nam, rủi ro chính **không phải là "lâu có lãi"** mà là **"không sống đủ lâu để có lãi"**: chỉ 3–5% startup còn hoạt động sau 5 năm.

---

## Phần 2. Chi phí trung bình mỗi quý

### 2.1 Mặt bằng quốc tế (chủ yếu ở Mỹ)

| Giai đoạn | Mức đốt tiền (burn) trung vị mỗi tháng | Quy ra mỗi **quý** | Quy ra VNĐ/quý | Nguồn |
|---|---|---|---|---|
| Tiền hạt giống (pre-seed) | 25–28 nghìn USD | 75–84 nghìn USD | **khoảng 2,0–2,2 tỷ** | [Stealth Agents](https://stealthagents.com/research/startup-burn-rate-benchmarks), [Carta State of Seed 2025](https://carta.com/learn/resources/state-of-seed-2025/) |
| Hạt giống (seed) | 75–100 nghìn USD | 225–300 nghìn USD | **khoảng 5,9–7,8 tỷ** | như trên; [Tom Tunguz](https://www.tomtunguz.com/monthly-burn-benchmarks/index.md) |

Độ tin cậy: trung bình. Các nguồn không thống nhất về cách tính (burn gộp hay burn ròng, có tính lương nhà sáng lập hay không).

### 2.2 Điều chỉnh cho Việt Nam

Phần lớn chi phí startup giai đoạn đầu là lương, nên chênh lệch lương quyết định mặt bằng chi phí:
- Lương IT bình quân ở Việt Nam khoảng **1.820 USD/tháng** ([VIR dẫn ITviec](https://vir.com.vn/apicenter@/print_article&i=121246)).
- Trung vị lương backend năm 2025 là **37,8 triệu/tháng**, fullstack 37,25 triệu ([ITviec](https://itviec.com/report/vietnam-it-salary-and-recruitment-market)).
- Mức này bằng khoảng 1/5–1/4 lương kỹ sư ở Mỹ. Vì vậy chi phí một startup giai đoạn đầu ở Việt Nam hợp lý ở mức **khoảng 1/5–1/3 mặt bằng Mỹ**, tức **0,4–0,8 tỷ/quý ở giai đoạn tiền hạt giống** và **1,2–2,6 tỷ/quý ở giai đoạn hạt giống**. Đây là ước tính của mình, không phải số liệu khảo sát.

### 2.3 So sánh với Synesis

| | Năm 1 | Năm 2 | Năm 3 | Năm 5 |
|---|---:|---:|---:|---:|
| Synesis, kịch bản cơ sở, **tỷ/quý** | **0,62** | 1,08 | 1,83 | 2,93 |
| Synesis, kịch bản tinh gọn (S3), tỷ/quý | **0,38** | 0,99 | 1,45 | 2,28 |
| Synesis, cơ sở, quy USD/tháng | khoảng 8 nghìn | khoảng 13,8 nghìn | khoảng 23 nghìn | khoảng 37,6 nghìn |
| Mức tham chiếu Việt Nam (ước tính) | 0,4–0,8 (pre-seed) | 0,4–0,8 → 1,2 | 1,2–2,6 (seed) | 1,2–2,6 |

**Nhận xét:**
- Chi phí Synesis **nằm trong vùng hợp lý** của startup Việt giai đoạn đầu. Mô hình không thổi phồng chi phí.
- Đề án SV9 ghi 195 triệu cho cả năm, tức **khoảng 49 triệu/quý**. Mức này thấp hơn mặt bằng **8–16 lần** và chỉ khả thi nếu đội ngũ gần như không nhận lương.
- Từ năm 3, chi phí Synesis tăng lên mức tương đương startup đã gọi xong vòng Seed. Nếu chưa có vòng Seed thật, phải giữ chi phí ở mức của kịch bản S3.

---

## Phần 3. So sánh thời gian hoàn vốn của Synesis với các công ty khác

| | Synesis S0 (cơ sở) | Synesis S3 (tinh gọn) | Synesis S4 (tinh gọn + đòn bẩy doanh thu) | Mặt bằng công ty cùng loại |
|---|---|---|---|---|
| EBITDA dương | khoảng Q2-2033 (**6,5 năm**) | Q4-2031 (5 năm) | Q2-2030 (**3,5 năm**) | 5–14 năm |
| Vốn cần huy động | 17,5 tỷ (khoảng 0,67 triệu USD) | 10,3 tỷ | 6,2 tỷ (khoảng 0,24 triệu USD) | Vòng Seed ở Việt Nam thường 1–3 triệu USD ([Ellty](https://www.ellty.com/investors/ho-chi-minh-city-seed-investors), nguồn tham khảo) |
| Hoàn vốn kế toán | khoảng 13,6 năm sau hoà vốn | | Sau năm 5 | Hiếm khi trước năm 10 |

**Đọc kết quả một cách trung thực:**
- **Kịch bản S0 (6,5 năm) thực ra nằm trong mặt bằng chung** của ngành. Vấn đề không phải "quá lâu" mà là cần 17,5 tỷ, trong khi tỷ lệ gọi vốn thành công ở Việt Nam chỉ khoảng 30% và vốn thiên thần rất hiếm.
- **Kịch bản S4 (3,5 năm) nhanh hơn hầu hết các công ty cùng loại**, kể cả Playtomic và Strava. Đây là tín hiệu **kế hoạch đang lạc quan**: chỉ nên đưa S4 cho nhà đầu tư khi đã có dữ liệu thử nghiệm (pilot) chứng minh.
- Số vốn cần thì nhỏ so với quy mô vòng Seed thông thường. Đây là lợi thế: Synesis chỉ cần một vòng thiên thần hoặc pre-seed, không cần chờ quỹ lớn.

Bối cảnh thị trường:
- Thị trường dịch vụ fitness Việt Nam khoảng **492 triệu USD (2025)**, tăng khoảng 10,8%/năm, với khoảng 720.000 khách trả phí ([Ken Research](https://www.kenresearch.com/industry-reports/vietnam-fitness-services-market.md)).
- Tỷ lệ người dân là hội viên phòng tập chỉ khoảng **6%** ([VnExpress](https://e.vnexpress.net/news/business/vietnam-s-growing-middle-class-pump-up-fitness-industry-3455202.html), số liệu cũ).
- Thị trường còn nhiều dư địa, nhưng người trả tiền còn ít.

---

## Phần 4. Đánh giá rủi ro Synesis

Thang điểm: **Khả năng xảy ra (K)** từ 1 đến 5 × **Tác động (T)** từ 1 đến 5 = **Điểm** (1–25).
- 15 điểm trở lên: 🔴 Cao.
- 8–14 điểm: 🟠 Trung bình.
- Dưới 8 điểm: 🟢 Thấp.

| # | Rủi ro | Nhóm | K | T | Điểm | Bằng chứng | Cách giảm thiểu |
|---|---|---|:-:|:-:|:-:|---|---|
| R1 | **Không gọi được vốn hoặc hết tiền trước khi hoà vốn** | Tài chính | 4 | 5 | 🔴 20 | Cần 17,5 tỷ (S0); 70% startup chết vì hết tiền; gọi vốn thành công ở Việt Nam khoảng 30% | Chạy kịch bản S3/S4; gọi vốn theo mốc; luôn giữ đủ tiền chi tiêu ≥ 12 tháng |
| R2 | **Luồng thanh toán chưa thu được hoa hồng; webhook không kiểm tra chữ ký; endpoint giả lập chuyển tiền mở công khai** | Kỹ thuật / Tài chính | 5 | 5 | 🔴 25 | Code: QR chuyển 100% tiền cho đối tác; `simulate-transfer` ai cũng gọi được | Sửa **trước khi nhận tiền thật**; kiểm thử xâm nhập (pentest); có thể dùng tính năng chia tiền của payOS hoặc thu phí theo hoá đơn |
| R3 | **Tỷ lệ mua giả định chưa được kiểm chứng** (1,5% mua gói huấn luyện viên, 2% mua thẻ gym) | Thị trường | 4 | 4 | 🔴 16 | Chỉ khoảng 6% dân số là hội viên phòng tập; chưa có dữ liệu thử nghiệm | Pilot 3 tháng với 2 phòng gym và 5 huấn luyện viên; đo tỷ lệ chuyển đổi thật |
| R4 | **Đối tác "ém khách"** (giao dịch ngoài app) | Mô hình kinh doanh | 4 | 4 | 🔴 16 | 62% doanh thu năm 5 phụ thuộc huấn luyện viên và gym; bài học của ClassPass | Cashback 100k đã có; thêm bảo hiểm buổi tập, đánh giá công khai, gói Club OS Pro |
| R5 | **Pháp lý dữ liệu và thanh toán**: Luật Bảo vệ dữ liệu cá nhân 2025, chuyển dữ liệu ra nước ngoài (Supabase đặt ở Singapore), giấy phép trung gian thanh toán nếu Synesis giữ tiền hộ | Pháp lý | 3 | 5 | 🔴 15 | Supabase lưu dữ liệu ngoài Việt Nam; dữ liệu vị trí và số điện thoại là dữ liệu nhạy cảm | Lập hồ sơ đánh giá tác động (đã tính trong chi phí ban đầu); không giữ tiền, để tiền đi thẳng qua payOS; thuê luật sư rà soát |
| R6 | **Chi phí nhân sự vượt kế hoạch / đốt tiền quá nhanh** | Tài chính | 3 | 4 | 🟠 12 | Nhân sự chiếm 67% chi phí; lương IT Việt Nam tăng hằng năm | Lương thấp kèm cổ phần năm đầu; tuyển theo mốc người dùng hoạt động hằng tháng (MAU) |
| R7 | **Bản quyền bản đồ**: app đang dùng ảnh bản đồ Google lấy trực tiếp từ server, không có giấy phép thương mại | Pháp lý / Kỹ thuật | 4 | 3 | 🟠 12 | Code dùng `mt1.google.com` | Chuyển sang Mapbox hoặc OpenStreetMap (đã tính trong mô hình) |
| R8 | **Cạnh tranh và giữ chân người dùng** (nhóm Facebook/Zalo miễn phí, Strava, app riêng của các chuỗi gym) | Thị trường | 4 | 3 | 🟠 12 | Mỗi tháng chỉ 40–50% người dùng còn hoạt động; tỷ lệ LTV/CAC 3,1x, sát ngưỡng tối thiểu | Tập trung vào lợi thế riêng là ghép bạn tập theo trình độ và Điểm Uy tín |
| R9 | **Nhà sáng lập thiếu thời gian và kinh nghiệm**: CEO vừa học đại học vừa quản lý khách sạn | Con người | 3 | 4 | 🟠 12 | Nhà đầu tư đánh giá rất cao đội ngũ toàn thời gian | Tìm đồng sáng lập phụ trách kỹ thuật (CTO) góp cổ phần; giao rõ việc; tham gia vườn ươm của trường |
| R10 | **Chi phí phần thưởng** (đổi điểm EXP lấy quà, cashback) | Vận hành | 3 | 3 | 🟠 9 | 1.000 EXP đổi được bình nước, người dùng kiếm tối đa khoảng 400 EXP/tuần, nghĩa là ngưỡng đổi quà quá thấp | Nâng ngưỡng; giới hạn số lần đổi mỗi tháng; nhờ nhãn hàng tài trợ quà |
| R11 | **Mùa vụ** (nghỉ hè, Tết, mùa thi) | Thị trường | 4 | 2 | 🟢 8 | Người dùng chính là sinh viên | Mở rộng sang nhân viên văn phòng; tổ chức sự kiện theo mùa |
| R12 | **Phụ thuộc nền tảng** (App Store, Supabase, payOS thay đổi giá hoặc chính sách) | Kỹ thuật | 2 | 3 | 🟢 6 | Đã so sánh các phương án thay thế trong sheet So_sanh_CSDL | Tránh khoá cứng vào một nhà cung cấp; có phương án di chuyển sang PostgreSQL tự quản lý |

### 4.1 Tổng hợp

| Mức | Số rủi ro | Các rủi ro |
|---|:-:|---|
| 🔴 Cao | 5 | R2 thanh toán, R1 vốn, R3 cầu thị trường, R4 ém khách, R5 pháp lý |
| 🟠 Trung bình | 5 | R6, R7, R8, R9, R10 |
| 🟢 Thấp | 2 | R11, R12 |

**Điểm rủi ro bình quân: 13,6/25, tức mức Trung bình–Cao.** So với mặt bằng startup Việt giai đoạn ý tưởng, mức này **không tệ hơn mặt bằng chung**, nhưng có **hai rủi ro chặn đường** phải xử lý trước mọi việc khác:

1. **R2 là rủi ro duy nhất đạt 25/25 nhưng cũng dễ sửa nhất**: chỉ cần khoảng 2–4 tuần làm việc của dev. Chưa sửa thì toàn bộ mô hình doanh thu chỉ nằm trên giấy.
2. **R3 quyết định R1**: khi đã có số liệu pilot thật, việc gọi vốn dễ hơn nhiều, và có thể chọn kịch bản S3/S4 một cách có căn cứ.

### 4.2 Lộ trình giảm rủi ro đề xuất

| Thời gian | Việc | Rủi ro xử lý |
|---|---|---|
| Tháng 0–1 | Sửa thanh toán, kiểm tra chữ ký webhook, khoá endpoint giả lập; đổi nguồn bản đồ | R2, R7 |
| Tháng 1–3 | Pilot với 2 gym, 5 huấn luyện viên, 3 CLB; đo tỷ lệ mua, tỷ lệ quay lại, tỷ lệ ém khách | R3, R4 |
| Tháng 2–3 | Luật sư rà soát dữ liệu cá nhân và luồng tiền; lập hồ sơ đánh giá tác động | R5 |
| Tháng 3–4 | Chốt kịch bản (S3 hoặc S4) theo dữ liệu pilot; gọi vốn thiên thần khoảng 2–3 tỷ để đủ chi tiêu 12 tháng | R1, R6 |
| Liên tục | Theo dõi tỷ lệ LTV/CAC (mục tiêu > 3x) và số tháng còn đủ tiền chi tiêu (mục tiêu > 12 tháng) | R1, R8 |

---

## Nguồn tham khảo

Carta: [thời gian giữa các vòng](https://carta.com/data/linkedin-time-between-rounds-lengthened-2025/) · [Seed lên Series A](https://carta.com/data/linkedin-seed-to-series-a-coin-flip-timing/) · [một thập kỷ](https://carta.com/data/linkedin-startup-decade-timeline-funding-milestones/) · [State of Seed 2025](https://carta.com/learn/resources/state-of-seed-2025/)
[SaaStr](https://www.saastr.com/your-seed-round-now-needs-to-last-3-years-what-3365-startups-tell-us-about-the-new-series-a-timeline) · [CB Insights](https://www.cbinsights.com/research/startup-failure-reasons-top/) · [Stealth Agents](https://stealthagents.com/research/startup-burn-rate-benchmarks) · [Tom Tunguz](https://www.tomtunguz.com/monthly-burn-benchmarks/index.md)
Strava: [Bloomberg](https://www.bloombergquint.com/amp/businessweek/strava-takes-on-peloton-pton-with-fitness-following-that-s-staying-loyal), [HBS](https://d3.harvard.edu/platform-digit/submission/strava-striding-for-kudos-and-connection/), [CNBC](https://www.cnbc.com/2021/07/18/in-peloton-competition-with-gyms-fitness-app-strava-could-win.html)
ClassPass: [Fast Company](https://www.fastcompany.com/3061728/is-the-classpass-model-sustainable), [Fortune](https://fortune.com/2017/05/05/classpass-funding/), [Business Insider](https://www.businessinsider.in/classpass-is-on-track-to-book-150-million-this-year-and-is-no-longer-losing-money-on-each-sale/articleshow/54416075.cms)
Mindbody: [SEC Q2-2018](https://www.sec.gov/Archives/edgar/data/0001458962/000145896218000007/a2018-q2_exhibit991.htm), [CFO.com](https://www.cfo.com/news/mindbody-to-be-sold-to-vista-equity-for-19b/658308/)
Meetup: [Fortune](https://fortune.com/2020/03/30/softbank-wework-meetup-alleycorp-acquisition/), [TechCrunch](https://techcrunch.com/2020/03/30/wework-sells-off-social-network-meetup-to-alleycorp-and-other-investors)
Playtomic: [Preqin](https://www.preqin.com/data/profile/asset/playtomic-s-l-/261425), [Fitt Insider](https://insider.fitt.co/press-release/playtomic-raises-over-e5-1-million-thanks-to-the-support-of-its-community/)
Uber: [City AM](https://www.cityam.com/uber-reports-first-ever-full-year-operating-profit-as-chief-hails-an-inflection-point/) · Grab: [SEC 6-K](https://www.sec.gov/Archives/edgar/data/1855612/000185561225000004/exhibit991-earningsrelease.htm), [Inside Retail](https://insideretail.asia/2026/02/12/record-q4-leads-grab-to-first-full-year-profit/)
MoMo: [VietnamFinance](https://vietnamfinance.vn/ky-lan-cong-nghe-momo-lan-dau-bao-lai-trong-nam-2024-d126492.html) · Tiki: [Báo Đầu tư](https://baodautu.vn/startup-cong-nghe-lo-nhieu-dinh-gia-cang-cao-d45730.html)
Việt Nam: [vnbusiness](https://vnbusiness.vn/vi-sao-startup-viet-de-dut-ganh-giua-duong.html) · [VCCI](https://www.vcci.com.vn/tin-tuc/10-nam-4000-startup-nhung-chi-co-4-ky-lan-tang-toc-cach-nao) · [VIR](https://vir.com.vn/vietnam-startup-funding-enters-a-period-of-capital-reset-145899.html) · [ITviec](https://itviec.com/report/vietnam-it-salary-and-recruitment-market) · [VIR lương IT](https://vir.com.vn/apicenter@/print_article&i=121246) · [Ken Research](https://www.kenresearch.com/industry-reports/vietnam-fitness-services-market.md) · [VnExpress](https://e.vnexpress.net/news/business/vietnam-s-growing-middle-class-pump-up-fitness-industry-3455202.html) · [Ellty](https://www.ellty.com/investors/ho-chi-minh-city-seed-investors)
