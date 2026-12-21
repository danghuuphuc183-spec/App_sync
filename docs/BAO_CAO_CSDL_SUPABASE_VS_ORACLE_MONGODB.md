# Báo cáo: Hạ tầng cơ sở dữ liệu cho Synesis — Supabase có đủ ổn định không, có cần mua Oracle hay MongoDB?

*Ngày lập: 21/12/2026 · Phạm vi: app Synesis (repo App_sync) · Liên quan: sheet `So_sanh_CSDL` trong `Synesis_PL_OPEX_Model.xlsx`*

---

## 1. Trả lời ngắn (cho người đọc vội)

| Câu hỏi | Kết luận |
|---|---|
| Supabase có ổn định không? | **Đủ ổn định cho giai đoạn hiện tại đến khoảng 100–300k MAU.** Cam kết 99,9%/tháng trên mỗi project. Năm 2025 có vài sự cố, phần lớn ở vùng us-east-1 hoặc ảnh hưởng toàn nền tảng trong vài giờ. |
| Có phải mua Oracle không? | **Không.** Oracle được thiết kế cho core banking và ERP lớn. Chỉ riêng license 1 máy chủ nhỏ đã khoảng **1,2 tỷ VNĐ**, tức gần bằng một nửa tổng vốn 3 năm của Synesis (2,57 tỷ). |
| Có nên chuyển sang MongoDB không? | **Không nên dùng làm DB chính.** Dữ liệu Synesis có quan hệ chặt và cần giao dịch ACID nhiều bảng: kèo, thành viên, chat, ledger UT, thanh toán. PostgreSQL phù hợp hơn. Chuyển sang MongoDB tốn khoảng 10 người-tháng, tương đương **286 triệu VNĐ**, để viết lại. |
| Rủi ro lớn nhất hiện nay nằm ở đâu? | **Ở chính code app, không phải ở Supabase.** Phần lớn dữ liệu còn nằm ở `localStorage` trình duyệt, đơn thanh toán chỉ giữ trong bộ nhớ server, và webhook bỏ qua kiểm tra chữ ký. Sửa 3 điểm này giúp app ổn định hơn nhiều so với việc đổi database. |
| Lộ trình đề xuất | Giai đoạn 1: Supabase Pro (Singapore) và sửa code. Giai đoạn 2: thêm sao lưu hằng ngày về cloud Việt Nam. Giai đoạn 3: khi đạt khoảng 300k–1 triệu MAU hoặc khi đối tác/luật yêu cầu, chuyển sang PostgreSQL trên cloud Việt Nam. Schema giữ nguyên vì vẫn là Postgres. |

---

## 2. Supabase ổn định đến mức nào? (dữ liệu thật)

### 2.1 Cam kết dịch vụ (SLA)
- Supabase cam kết **≥ 99,9% thời gian khả dụng mỗi tháng**. SLA tính riêng cho từng project ([Supabase SLA docs](https://supabase.com/docs/guides/platform/sla), [supabase.com/sla](https://supabase.com/sla)).
- 99,9% tương đương được phép **ngừng tối đa khoảng 43 phút/tháng** mà vẫn đúng cam kết.
- Ngân hàng thường đặt mục tiêu 99,95–99,99% cho hệ thống lõi. Một app tìm bạn chơi thể thao như Synesis không cần mức đó trong 2–3 năm đầu.

### 2.2 Sự cố thực tế năm 2025–2026

| Thời điểm | Sự cố | Thời lượng | Có ảnh hưởng Synesis nếu đặt ở Singapore? |
|---|---|---|---|
| 20/10/2025 | Sập vùng us-east-1, kéo theo sự cố AWS toàn cầu | ~16 giờ | Không trực tiếp (khác vùng) |
| 23/10/2025 | Management API chậm ở EU và US | ~4 giờ | Không (chỉ ảnh hưởng dashboard, không ảnh hưởng DB) |
| 27/10/2025 | Độ trễ và lỗi tăng trên toàn nền tảng | ~4 giờ | **Có thể** |
| 06/11/2025 | Log ingestion chậm hoặc mất | ~4 giờ | Ít (chỉ ảnh hưởng log) |
| 17/12/2025 | Data API chậm ở us-east-1 | ~1 giờ | Không |
| 12/02/2026 | Sự cố có postmortem công khai | — | Supabase thừa nhận đã cập nhật trạng thái chậm |

Nguồn: [status.supabase.com – us-east-1](https://status.supabase.com/incidents/595nsxm9hj59), [isdown – us-east-1 outage](https://isdown.app/status/supabase/incidents/461793-regional-outage-service-disruption-in-us-east-1-n-virginia), [isdown – platform degradation](https://isdown.app/status/supabase/incidents/466429-platform-service-degradation-increased-latency-and-high-error-rates), [isdown – Management API](https://isdown.app/status/supabase/incidents/464799-degraded-management-api-performance-in-eu-and-us-regions), [isdown – log ingestion](https://isdown.app/status/supabase/incidents/471624-delays-and-intermittent-drops-in-log-ingestion-across-multiple-projects), [isdown – Data API us-east-1](https://isdown.app/status/supabase/incidents/490797-increased-latency-and-occasional-timeouts-on-requests-to-data-apis-for-projects-in-us-east-1), [Supabase blog – 12/02/2026](https://supabase.com/blog/supabase-incident-on-february-12-2026), [StatusGator](https://statusgator.com/services/supabase/dashboard).

> Lưu ý: số liệu của các trang theo dõi bên thứ ba (isdown, StatusGator) có thể lệch so với trang chính thức. Supabase chưa công bố con số uptime cả năm 2025.

**Phản biện:** 2025 là năm sự cố cloud diễn ra trên toàn cầu (AWS us-east-1, Cloudflare và nhiều nhà cung cấp khác). Một doanh nghiệp tự dựng server Oracle trong phòng máy riêng cũng không tránh được rủi ro: mất điện, hỏng ổ đĩa, DBA nghỉ việc. Với nhóm 2 dev, **rủi ro tự vận hành thường lớn hơn rủi ro dùng dịch vụ managed.**

### 2.3 Điểm yếu thật của Supabase cần biết
1. **Gói Free không dùng cho sản phẩm thật được.** Project bị tạm dừng nếu không hoạt động một thời gian, và không có bản sao lưu tải về được. Cần lên **Pro (25 USD/tháng, ~650k VNĐ)**, khoản này đã có trong mô hình.
2. **Chi phí tăng mạnh khi vượt 100k MAU** (0,00325 USD/MAU) và theo băng thông egress. Sheet `So_sanh_CSDL` cho thấy ở mốc 1 triệu MAU, tự vận hành tại Việt Nam rẻ hơn (389 triệu so với 486 triệu VNĐ/tháng).
3. **Dữ liệu nằm ở Singapore.** Điều này liên quan tới luật Việt Nam (xem mục 5).
4. **Bước nhảy giá lên gói Team là 599 USD/tháng** ([Quantrimang](https://quantrimang.com/supabase-va-firebase-217285)). Chỉ cần gói này khi có yêu cầu SOC2/SSO từ đối tác doanh nghiệp.

### 2.4 Điểm mạnh giảm rủi ro "bị khoá chặt" (lock-in)
- Supabase **chạy trên PostgreSQL chuẩn và mã nguồn mở**. Khi muốn rời đi, có thể `pg_dump` sang bất kỳ máy chủ Postgres nào, kể cả Viettel, VNG, FPT hay AWS ([Leanware](https://leanware.co/insights/supabase-vs-firebase-complete-comparison-guide), [Startupik](https://startupik.com/supabase-vs-firebase-best-backend-platform-for-startups-compared/)).
- Có thể **tự host Supabase** (bản self-hosted) trên cloud Việt Nam, giữ nguyên Auth, RLS và API. Đây là "lối thoát" rẻ hơn nhiều so với viết lại cho MongoDB.

---

## 3. Có nên mua Oracle?

### 3.1 Giá thật
| Hạng mục | Giá niêm yết | Quy đổi (26.000đ/USD) |
|---|---|---|
| Oracle Database Enterprise Edition | 47.500 USD / processor | ~1,24 tỷ VNĐ |
| Hoặc theo người dùng (Named User Plus) | 950 USD / user, tối thiểu 25 user/processor | ~617 triệu VNĐ |
| Hỗ trợ kỹ thuật hằng năm | 22% giá license | ~272 triệu VNĐ/năm |
| Tuỳ chọn RAC (chạy cụm chịu lỗi) | +23.000 USD / processor | +~598 triệu VNĐ |
| Active Data Guard (bản sao dự phòng) | +11.500 USD / processor | +~299 triệu VNĐ |

Nguồn: [Redress Compliance – Oracle price list](https://redresscompliance.com/oracle-technology-price-list), [Redress – Oracle DB license cost 2026](https://redresscompliance.com/oracle-database-license-cost-2026), [Oracle Licensing Experts](https://oraclelicensingexperts.com/oracle-technology-price-list), [Oracle Technology Price List (bản cũ)](https://oracle.com/au/a/ocom/docs/corporate/pricing/technology-price-list-070617.pdf). Đây là giá niêm yết; giá đàm phán thường thấp hơn. CPU x86 tính hệ số lõi 0,5.

**So sánh:** một cấu hình Oracle tối thiểu có dự phòng (EE + Data Guard + support năm đầu) tốn khoảng **1,8 tỷ VNĐ**, chưa tính máy chủ và DBA. Trong khi đó, tổng chi phí Supabase ở mốc 10k–50k MAU chỉ khoảng **3,8–19,7 triệu VNĐ/tháng** (sheet `So_sanh_CSDL`), không có phí license, không cần DBA.

### 3.2 Vì sao ngân hàng Việt Nam vẫn dùng Oracle?
Họ không chọn Oracle vì Oracle "ổn định hơn PostgreSQL". Họ mua **phần mềm core banking đóng gói** (Oracle FLEXCUBE, Temenos T24), và các gói này đi kèm database đã được nhà cung cấp chứng nhận:
- Nam A Bank vận hành **Oracle FLEXCUBE 14.8** ([Tiền Phong](https://tienphong.vn/nam-a-bank-chinh-thuc-van-hanh-he-thong-core-banking-moi-va-ra-mat-open-banking-30-post1856628.tpo)).
- BVBank nâng cấp Oracle FLEXCUBE, dự kiến chạy từ quý 2/2027 ([VnEconomy](https://vneconomy.vn/bvbank-nang-cap-core-banking-chuan-bi-cho-giai-doan-chuyen-doi-so-toan-dien.htm)).
- Public Bank Vietnam chọn Oracle FLEXCUBE ([VnEconomy EN](https://en.vneconomy.vn/public-bank-vietnam-adopts-oracle-flexcube-core-banking-solution.htm)).
- PVcomBank chuyển sang **Temenos T24**; T24 được 16 đơn vị tài chính – ngân hàng sử dụng ([Báo Đầu tư](https://baodautu.vn/pvcombank-va-cu-dot-pha-core-t24-d60882.html)).
- VPBank chạy Temenos trên Red Hat OpenShift ([The Asian Banker](https://www.theasianbanker.com/updates-and-articles/vpbank-modernises-its-core-to-drive-speed-resilience-and-business-agility)).
- Oracle chiếm khoảng 25% số ngân hàng tính theo core banking ([dev.to](https://dev.to/victorleungtw/core-banking-market-in-vietnam-marketing-strategies-and-competitive-landscape-2akk)).

→ **Kết luận:** Oracle là lựa chọn của **ngân hàng mua phần mềm lõi trọn gói và chịu kiểm toán của Ngân hàng Nhà nước**. Synesis không thuộc nhóm này, nên không có lý do mua Oracle.

---

## 4. MongoDB: khi nào hợp, khi nào không

| Tiêu chí | MongoDB | PostgreSQL (Supabase) |
|---|---|---|
| Mô hình dữ liệu | Document (JSON), schema linh hoạt | Quan hệ, có thêm JSONB cho phần linh hoạt |
| Giao dịch nhiều bảng (trừ UT, ghi ledger, tạo đơn) | Có nhưng phức tạp, không phải thế mạnh | Thế mạnh cốt lõi (ACID) |
| Phân quyền theo dòng (RLS) mà app đang dùng | Không có, phải tự viết ở backend | Có sẵn |
| Auth đi kèm | Không (phải thêm Cognito hoặc tự viết) | Có (Google, OTP điện thoại, đang dùng) |
| Bản đồ / vị trí sân | Có geo index | PostGIS rất mạnh |
| Chi phí chuyển đổi cho Synesis | ~10 người-tháng ≈ 286 triệu VNĐ | 0 |

Nguồn so sánh chung: [DB-Engines](https://db-engines.com/en/system/MongoDB%3BOracle%3BPostgreSQL), [StackShare](https://stackshare.io/stackups/mongodb-vs-oracle-vs-postgresql). Một ví dụ về việc chuyển ngược từ MongoDB sang PostgreSQL: [Product Hunt – migration story](https://www.producthunt.com/stories/our-great-migration-from-mongodb-to-postgresql).

**MongoDB chỉ nên dùng cho phần phụ:** log hoạt động, feed, dữ liệu analytics. Không nên dùng cho phần chứa tiền và quan hệ người–kèo.

---

## 5. Khảo sát: doanh nghiệp công nghệ Việt Nam xây database thế nào?

| Nhóm doanh nghiệp | Ví dụ | Database chính | Vì sao | Nguồn |
|---|---|---|---|---|
| **Ngân hàng (core banking)** | Nam A Bank, BVBank, Public Bank VN, PVcomBank, VPBank | Oracle (đi kèm FLEXCUBE), hoặc nền tảng Temenos T24 | Mua phần mềm lõi trọn gói, chịu quy định của NHNN | Mục 3.2 |
| **Thương mại điện tử quy mô lớn** | Shopee (khu vực, có đội ở VN) | **MySQL** chứa phần lớn dữ liệu, **TiDB** (tương thích MySQL, phân tán) khi bảng vượt ~10 triệu dòng hoặc 10 GB; 80% DB dưới 50 GB | Mã nguồn mở, mở rộng ngang không cần sharding thủ công | [PingCAP – Shopee](https://pingcap.com/case-studies/choosing-right-database-for-your-applications), [Tencent Cloud](https://cloud.tencent.com/developer/news/568967) |
| **Thương mại điện tử nội địa** | Tiki | **MySQL** + **Kafka/Debezium (CDC)** để đồng bộ dữ liệu giữa các service; kiến trúc high-concurrency, eventual consistency | Mã nguồn mở, kỹ sư dễ tuyển | [Viblo – CDC ở Tiki](https://viblo.asia/p/change-data-capture-cau-hinh-connector-voi-kafka-EvbLbBMPLnk), [Slide Grokking TechTalk – Tiki](https://de2.slideshare.net/GrokkingVN/grokking-techtalk-33-high-concurrency-architecture-at-tiki), [Tiki Engineering – Arcturus](https://medium.com/tiki-engineering/arcturus-inventory-processing-system-cca62076518b), [TopDev – thiết kế DB (cựu Head of Tech Tiki)](https://www.slideshare.net/slideshow/high-performance-and-scalability-database-design/79107435) |
| **Nhà cung cấp cloud Việt Nam** | VNG Cloud (vDB), Viettel IDC (vDBS) | Bán **PostgreSQL / MySQL managed**: chạy 1 node hoặc cụm 1 writer + N reader | Đáp ứng nhu cầu lưu dữ liệu tại Việt Nam | [VNG Cloud vDB](https://vngcloud.vn/product/vdb), [VNG – PostgreSQL Cluster](https://docs.vngcloud.vn/vng-cloud-document/vdb/relational-database-service-rds/postgresql-cluster/create-and-manage-postgresql-cluster), [Viettel Database Service](https://viettelidc.com.vn/uploadimage/Root/root/VIETTEL-DATABASE-SERVICE2-3.pdf) |
| **Thị trường tuyển dụng** | Tin tuyển dụng database tại VN | PostgreSQL và MySQL được yêu cầu phổ biến nhất | Dễ tuyển người, chi phí thấp | [ITviec – Database jobs](https://itviec.com/it-jobs/database), [TopDev – vận hành MySQL](https://topdev.vn/blog/kinh-nghiem-van-hanh-mysql/) |
| **Startup giai đoạn đầu** | Nhóm nhỏ, MVP | **BaaS**: Firebase (NoSQL) hoặc Supabase (PostgreSQL) | Không cần DevOps; ra mắt nhanh | [Quantrimang – Supabase vs Firebase 2026](https://quantrimang.com/supabase-va-firebase-217285) |

**Giới hạn của khảo sát:** không tìm được nguồn công khai, đáng tin cậy mô tả database của MoMo, Zalo/VNG (phần sản phẩm) hay Be. Báo cáo không suy đoán về các công ty này. Số liệu Shopee là từ năm 2019–2020 và có thể đã thay đổi.

### Quy luật rút ra
1. **Doanh nghiệp internet tiêu dùng ở Việt Nam chủ yếu dùng database mã nguồn mở** (MySQL/PostgreSQL), sau đó mới thêm Redis, Kafka, Elasticsearch khi lớn. Không thấy họ mua Oracle cho sản phẩm tiêu dùng.
2. **Oracle gần như chỉ xuất hiện ở ngân hàng, bảo hiểm và doanh nghiệp nhà nước** dùng phần mềm lõi đóng gói.
3. **Startup bắt đầu bằng BaaS rồi chuyển dần** sang Postgres/MySQL tự quản hoặc managed khi đủ lớn. Đây chính là lộ trình đề xuất cho Synesis.

---

## 6. Góc pháp lý: lưu trữ dữ liệu tại Việt Nam

- **Nghị định 53/2022/NĐ-CP** (hiệu lực từ 01/10/2022) hướng dẫn Luật An ninh mạng. Các dịch vụ như viễn thông, lưu trữ và chia sẻ dữ liệu trên mạng, thương mại điện tử, mạng xã hội phải **lưu trữ tại Việt Nam** thông tin cá nhân của người dùng và dữ liệu do người dùng tạo ra, **tối thiểu 24 tháng** ([KPMG](https://advisory.kpmg.us:443/content/dam/kpmg/vn/pdf/Legal-Update/2022/9/legal-alert-for-decree-53-guiding-cybersecurity-law-vn.pdf), [Deloitte](https://www2.deloitte.com/content/dam/Deloitte/vn/Documents/tax/vn-tax-alert-decree-53-vi.pdf), [GV Lawyers](https://gvlawyers.com.vn/wp-content/uploads/2022/11/VN_Legal-alert-for-Decree-53-on-Cybersecurity.pdf), [Luật Minh Khuê](https://luatminhkhue.vn/du-lieu-tren-khong-gian-mang-phai-luu-tru-tai-viet-nam.aspx), [Viettimes](https://viettimes.vn/nhung-loai-du-lieu-nao-phai-duoc-luu-tru-tai-viet-nam-post159713.html)).
- **Doanh nghiệp trong nước** chịu yêu cầu này trực tiếp ([Tilleke & Gibbins](https://www.tilleke.com/insights/what-do-vietnams-new-data-localization-requirements-mean-for-domestic-enterprises/?page=18)). Vẫn còn điểm chưa rõ: dữ liệu đặt trên cloud nước ngoài có được coi là "lưu trữ tại Việt Nam" không.
- Synesis có chat, hồ sơ người dùng và thanh toán, nên **nhiều khả năng thuộc phạm vi áp dụng.** Đây là ý kiến phân tích, không phải tư vấn pháp lý. Nên hỏi luật sư (khoản này đã có trong sheet `Outsource`).

**Cách giải quyết rẻ:** vẫn chạy Supabase ở Singapore, nhưng **sao lưu toàn bộ DB hằng ngày (`pg_dump`) về object storage của Viettel IDC hoặc VNG Cloud**, giữ tối thiểu 24 tháng. Chi phí ước tính vài trăm nghìn đến 1–2 triệu VNĐ/tháng ở quy mô nhỏ. Cần báo giá thật trước khi chốt.

---

## 7. Lộ trình đề xuất cho Synesis

| Giai đoạn | Khi nào | Làm gì | Chi phí DB/tháng (từ `So_sanh_CSDL`) |
|---|---|---|---|
| **0. Sửa nền móng** (ưu tiên cao nhất) | Ngay bây giờ | Chuyển dữ liệu từ `localStorage` lên bảng Supabase; lưu đơn thanh toán vào DB thay vì bộ nhớ; kiểm tra chữ ký webhook payOS; khoá `/api/payment/simulate-transfer` | 0 (chỉ công dev) |
| **1. Supabase Pro** | Trước khi ra mắt công khai | Gói Pro, vùng Singapore (ap-southeast-1), bật backup hằng ngày; thêm PITR khi có doanh thu | ~3,8 triệu ở 10k MAU |
| **2. Supabase + bản sao tại VN** | Khi có người dùng thật hoặc đối tác gym/ngân hàng hỏi | Job `pg_dump` hằng đêm về Viettel/VNG; theo dõi trạng thái qua status.supabase.com; app hiển thị thông báo thân thiện khi DB lỗi | +~1–2 triệu (ước tính) |
| **3. Đánh giá lại** | 100k–300k MAU | So sánh hoá đơn Supabase thật với báo giá vDB/vDBS; đàm phán Supabase Enterprise | 48–156 triệu |
| **4. Chuyển sang PostgreSQL tại VN** | ~1 triệu MAU, hoặc khi luật/đối tác bắt buộc | Supabase self-host hoặc PostgreSQL managed trên cloud VN; schema giữ nguyên; tốn ~5 người-tháng (~143 triệu) | ~389 triệu (rẻ nhất ở mốc này) |

**Không làm:** mua Oracle; viết lại sang MongoDB.

---

## 8. Phản biện chính kết luận này

| Phản biện | Trả lời |
|---|---|
| "Supabase là startup, lỡ họ phá sản?" | Rủi ro có thật nhưng được giảm nhờ Postgres chuẩn và mã nguồn mở: dữ liệu và schema chuyển đi được trong vài ngày đến vài tuần. Với Firebase hay MongoDB Atlas thì việc này khó hơn nhiều. |
| "Oracle bền hơn, ngân hàng tin dùng mà?" | Ngân hàng tin **phần mềm core banking** của nhà cung cấp, và mỗi năm trả hàng tỷ đồng cho support cùng đội DBA. Synesis không có doanh thu để gánh khoản đó, và dữ liệu không đòi hỏi mức đó. |
| "MongoDB mở rộng dễ hơn khi có triệu user?" | Shopee mở rộng bằng MySQL + TiDB; Tiki bằng MySQL + Kafka. Ở quy mô Việt Nam, database quan hệ mở rộng tốt. Synesis còn cách mốc 1 triệu MAU rất xa (mô hình 3 năm chỉ khoảng 100k user đăng ký). |
| "99,9% là chưa đủ?" | 43 phút/tháng là chấp nhận được với app hẹn kèo thể thao. Ngoài ra, sự cố hiện nay do code (mất dữ liệu `localStorage`, mất đơn khi server khởi động lại) còn gây hại nhiều hơn mức 0,1% thời gian ngừng của Supabase. |
