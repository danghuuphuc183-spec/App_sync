"""Build Synesis P/L + OPEX model workbook."""
import sys
from openpyxl import Workbook
from openpyxl.styles import Font, PatternFill, Alignment, Border, Side
from openpyxl.utils import get_column_letter as L
from openpyxl.comments import Comment

OUT = sys.argv[1]
FONT = "Arial"
BLUE = Font(name=FONT, color="0000FF", size=10)
BLACK = Font(name=FONT, color="000000", size=10)
GREEN = Font(name=FONT, color="008000", size=10)
BOLD = Font(name=FONT, bold=True, size=10)
HEAD = Font(name=FONT, bold=True, color="FFFFFF", size=10)
TITLE = Font(name=FONT, bold=True, size=14)
SUB = Font(name=FONT, italic=True, size=9, color="555555")
YELLOW = PatternFill("solid", fgColor="FFFF00")
HFILL = PatternFill("solid", fgColor="1F4E78")
SFILL = PatternFill("solid", fgColor="DDEBF7")
TFILL = PatternFill("solid", fgColor="F2F2F2")
THIN = Side(style="thin", color="BFBFBF")
TOPLINE = Border(top=Side(style="thin", color="000000"))
VND = '#,##0;(#,##0);"-"'
USD = '#,##0.00;(#,##0.00);"-"'
PCT = '0.0%;(0.0%);"-"'
NUM = '#,##0;(#,##0);"-"'
WRAP = Alignment(wrap_text=True, vertical="top")

QCOLS = list(range(3, 23))          # C..V (20 quý)
QL = [L(c) for c in QCOLS]
YCOLS = [23, 24, 25, 26, 27]        # W..AA
NOTE = 28                           # AB
QUARTERS = [f"Q{q}-{y}" for y in (2027, 2028, 2029, 2030, 2031) for q in (1, 2, 3, 4)]
YEARS = [f"Năm {k+1} ({2027+k})" for k in range(5)]
YR = [(QL[4*j], QL[4*j+3]) for j in range(5)]

wb = Workbook()
wb.remove(wb.active)


def sheet(name, widths):
    ws = wb.create_sheet(name)
    for col, w in widths.items():
        ws.column_dimensions[col].width = w
    ws.sheet_view.showGridLines = False
    return ws


def cell(ws, ref, value, font=BLACK, fmt=None, fill=None, align=None, border=None):
    c = ws[ref]
    c.value = value
    c.font = font
    if fmt:
        c.number_format = fmt
    if fill:
        c.fill = fill
    if align:
        c.alignment = align
    if border:
        c.border = border
    return c


def header_row(ws, r, labels_by_col):
    for col, text in labels_by_col.items():
        cell(ws, f"{col}{r}", text, HEAD, fill=HFILL, align=Alignment(horizontal="center", vertical="center", wrap_text=True))


def q_header(ws, r, first="Hạng mục", second="Đơn vị / cách tính", note="Nguồn / ghi chú"):
    labels = {"A": first, "B": second}
    for i, c in enumerate(QL):
        labels[c] = QUARTERS[i]
    for i, c in enumerate(YCOLS):
        labels[L(c)] = YEARS[i]
    labels[L(NOTE)] = note
    header_row(ws, r, labels)
    ws.freeze_panes = f"C{r+1}"


def section(ws, r, text, last_col=NOTE):
    for c in range(1, last_col + 1):
        ws.cell(row=r, column=c).fill = SFILL
    cell(ws, f"A{r}", text, BOLD, fill=SFILL)


def qrow(ws, r, label, unit, fn, fmt=VND, font=BLACK, kind="flow", note=None, bold=False, inputs=False):
    """fn(col_letter, idx) -> formula/value for each quarter. kind: flow|stock|avg|none."""
    cell(ws, f"A{r}", label, BOLD if bold else BLACK)
    cell(ws, f"B{r}", unit, SUB)
    for i, c in enumerate(QL):
        v = fn(c, i)
        f = BLUE if inputs else (BOLD if bold else font)
        cc = cell(ws, f"{c}{r}", v, f, fmt)
        if inputs:
            cc.fill = YELLOW
    yr = YR
    for j, (a, b) in enumerate(yr):
        col = L(YCOLS[j])
        if kind == "flow":
            v = f"=SUM({a}{r}:{b}{r})"
        elif kind == "stock":
            v = f"={b}{r}"
        elif kind == "avg":
            v = f"=AVERAGE({a}{r}:{b}{r})"
        else:
            v = None
        if v:
            cell(ws, f"{col}{r}", v, BOLD if bold else BLACK, fmt, fill=TFILL)
    if note:
        cell(ws, f"{L(NOTE)}{r}", note, SUB, align=WRAP)
    if bold:
        for c in range(1, NOTE):
            ws.cell(row=r, column=c).border = TOPLINE
    return r


# =====================================================================
# 1. HUONG DAN
# =====================================================================
ws = sheet("Huong_dan", {"A": 3, "B": 34, "C": 110})
cell(ws, "B2", "SYNESIS — MÔ HÌNH P/L, OPEX & DÒNG TIỀN 5 NĂM (20 QUÝ) KHI PHÁT HÀNH APP STORE + CH PLAY", TITLE)
cell(ws, "B3", "Đơn vị tiền: VNĐ (trừ khi ghi USD/EUR). Kỳ: Q1-2027 → Q4-2031. Lập ngày 21/12/2026. Mọi số trên các sheet tính bằng công thức từ sheet Tham_so, Gia_dinh, Bang_gia.", SUB)
rows = [
    ("Cách dùng", "Chỉ sửa ô NỀN VÀNG, CHỮ XANH. Mọi ô chữ đen là công thức, tự cập nhật."),
    ("Kịch bản", "Tham_so!C6: 1 = Thận trọng (60% users), 2 = Cơ sở, 3 = Tăng trưởng nhanh (150% users)."),
    ("Màu chữ", "Xanh dương = số nhập tay / giả định · Đen = công thức · Xanh lá = lấy từ sheet khác."),
    ("Độ tin cậy giá", "Cột 'Độ tin cậy' ở Bang_gia: 'Chính thức' = trang giá của hãng; 'Bên thứ 3' = blog/công cụ so giá; 'Ước tính – cần báo giá' = chưa có bảng giá công khai, phải xin báo giá trước khi chốt ngân sách."),
    ("", ""),
    ("DANH SÁCH SHEET", ""),
    ("Tham_so", "Các tham số đơn lẻ: tỷ giá, lương, tỷ lệ hoa hồng, thuế, BHXH, hành vi người dùng."),
    ("Gia_dinh", "Giả định theo quý: số người dùng, nhân sự (FTE), sự kiện campus, gọi vốn, tài trợ nhãn hàng."),
    ("Bang_gia", "Bảng giá phần mềm/dịch vụ thật, kèm link nguồn, ngày kiểm tra và độ tin cậy."),
    ("Chi_phi_ban_dau", "Chi phí khởi tạo: thành lập công ty, pháp lý, lên store, pentest, thiết bị (CAPEX)."),
    ("Outsource", "Thuê ngoài: luật sư doanh nghiệp, bảo vệ dữ liệu cá nhân, kế toán, pentest, QA, agency."),
    ("OPEX_Quy", "Chi phí vận hành theo quý: hạ tầng (tính theo user), nhân sự, marketing, phần thưởng, thuê ngoài, hành chính."),
    ("Doanh_thu", "Doanh thu theo quý từ hoa hồng HLV, phòng gym, CLB, vé sự kiện, gói Club OS, tài trợ nhãn hàng."),
    ("PL", "Báo cáo lãi lỗ chuẩn công ty công nghệ: Doanh thu → Giá vốn → Lợi nhuận gộp → R&D / S&M / G&A → EBITDA → Thuế → Lãi ròng + KPI theo user."),
    ("Dong_tien", "Dòng tiền & runway: tiền đầu kỳ, lãi/lỗ, khấu hao, CAPEX, vốn góp/gọi vốn, tiền cuối kỳ."),
    ("So_sanh_CSDL", "So sánh Supabase vs AWS RDS PostgreSQL vs MongoDB Atlas vs tự vận hành PostgreSQL ở các mốc 10k → 1 triệu MAU."),
    ("Thao_luan_BD_Dev", "Biên bản trao đổi giữa Business Development và Senior Developer: lý do của các giả định chính."),
    ("Data_story", "Câu chuyện 5 màn kèm biểu đồ: chi phí thật, doanh thu đến từ đâu, khi nào có lãi, đề xuất."),
    ("Phan_bien", "4 câu hỏi chính (chi phí ban đầu, hoàn vốn, nguồn doanh thu, ROI/ROE) + câu hỏi phản biện và cách trả lời."),
    ("Hoa_von", "Điểm hoà vốn: tách chi phí biến đổi / thu hút user / cố định, MAU cần để hoà vốn, dòng tiền tự do lũy kế, LTV/CAC."),
    ("ROI_ROE", "ROI kế toán, ROE theo năm, ROI nhà đầu tư theo bội số định giá."),
    ("Do_nhay", "Kết quả chạy lại mô hình với 9 kịch bản (thận trọng, tăng trưởng, tinh gọn, từng đòn bẩy doanh thu). Giá trị tĩnh."),
    ("", ""),
    ("LƯU Ý QUAN TRỌNG", ""),
    ("1", "Code hiện tại là web PWA (Next.js). Để lên App Store/CH Play cần đóng gói native (Capacitor hoặc Expo/React Native) — chi phí nằm ở nhân sự mobile + Expo EAS + phí developer Apple/Google."),
    ("2", "Synesis bán dịch vụ thực tế (buổi HLV, thẻ gym, phí CLB) nên KHÔNG bắt buộc dùng In-App Purchase của Apple/Google → không mất 15–30% phí store. Nếu sau này bán gói số (Club OS Pro trong app) thì phải xem lại quy định IAP."),
    ("3", "Supabase đặt máy chủ ở nước ngoài (Singapore) → theo Luật BVDLCN 2025 & NĐ 356/2025 cần hồ sơ đánh giá tác động chuyển dữ liệu ra nước ngoài. Đã đưa vào Chi_phi_ban_dau."),
    ("4", "Mọi giá 'Ước tính – cần báo giá' phải thay bằng báo giá thật trước khi trình nhà đầu tư."),
]
r = 5
for a, b in rows:
    cell(ws, f"B{r}", a, BOLD if (a.isupper() or a in ("Cách dùng", "Kịch bản", "Màu chữ", "Độ tin cậy giá")) else BLACK, align=WRAP)
    cell(ws, f"C{r}", b, BLACK, align=WRAP)
    r += 1
cell(ws, f"B{r+1}", "Ví dụ ô nhập:", BOLD)
cell(ws, f"C{r+1}", 26000, BLUE, VND, fill=YELLOW)

# =====================================================================
# 2. THAM SO (scalar inputs)
# =====================================================================
ts = sheet("Tham_so", {"A": 3, "B": 52, "C": 16, "D": 16, "E": 70})
cell(ts, "B2", "THAM SỐ ĐẦU VÀO (chỉ sửa ô vàng)", TITLE)
header_row(ts, 4, {"B": "Tham số", "C": "Giá trị", "D": "Đơn vị", "E": "Nguồn / lý do"})
P = {}  # key -> absolute ref "Tham_so!$C$n"
params = [
    ("H", "CHUNG"),
    ("scenario", "Kịch bản người dùng (1 Thận trọng / 2 Cơ sở / 3 Tăng trưởng)", 2, "chọn", "Chọn kịch bản. Hệ số ở 3 dòng dưới."),
    ("sc1", "Hệ số users — Thận trọng", 0.6, "x", "Giả định BD"),
    ("sc2", "Hệ số users — Cơ sở", 1.0, "x", "Giả định BD"),
    ("sc3", "Hệ số users — Tăng trưởng", 1.5, "x", "Giả định BD"),
    ("fx_usd", "Tỷ giá USD/VNĐ", 26000, "VNĐ", "Giả định; đối chiếu tỷ giá bán Vietcombank khi chốt"),
    ("fx_eur", "Tỷ giá EUR/VNĐ", 30000, "VNĐ", "Giả định; đối chiếu Vietcombank"),
    ("H", "HÀNH VI NGƯỜI DÙNG (Senior dev ước tính từ code app)"),
    ("sms_signup", "SMS OTP / người đăng ký mới", 1.5, "SMS", "1 lần gửi + ~50% gửi lại; Google login không tốn SMS"),
    ("sms_relogin", "SMS OTP / MAU / tháng (đăng nhập lại)", 0.15, "SMS", "Phiên Supabase tự gia hạn (persistSession) nên ít phải OTP lại"),
    ("map_share", "% MAU mở bản đồ (tính phí Mapbox mobile)", 0.7, "%", "Bản đồ/kèo là tính năng lõi"),
    ("places_req", "Lượt Places Autocomplete / MAU / tháng", 4, "lượt", "Tìm địa điểm khi tạo kèo (D34)"),
    ("egress_gb", "Băng thông (egress) / MAU / tháng", 0.15, "GB", "Feed ảnh + chat; video reels đẩy sang R2"),
    ("db_mb", "Dung lượng DB / user đăng ký", 2, "MB", "Kèo, chat, nhật ký tập, ledger UT"),
    ("media_gb", "Ảnh/video lưu trữ / user đăng ký", 0.05, "GB", "Ảnh bài đăng nén + reels ngắn"),
    ("H", "DOANH THU (từ code: payos-client.ts, coaching.data.ts, D37)"),
    ("coach_rate", "% MAU mua gói HLV / quý (khi phủ đối tác 100%)", 0.015, "%", "Giả định BD"),
    ("coach_avg", "Giá trị gói HLV trung bình", 3800000, "VNĐ", "coaching.data.ts: gói 10 buổi 3,6–4,0 triệu"),
    ("coach_new_share", "% giao dịch HLV là học viên mới", 0.7, "%", "Giả định BD"),
    ("coach_fee_new", "Hoa hồng HLV — học viên mới", 0.18, "%", "payos-client.ts (coaching_starter 18%)"),
    ("coach_fee_rep", "Hoa hồng HLV — tái ký", 0.08, "%", "payos-client.ts (coaching_reorder 8%)"),
    ("gym_rate", "% MAU mua thẻ/vé gym qua app / quý (khi phủ 100%)", 0.02, "%", "Giả định BD"),
    ("gym_avg", "Giá trị thẻ gym trung bình", 1500000, "VNĐ", "Giả định: thẻ 3 tháng ~500k/tháng — cần khảo sát giá phòng tập đối tác"),
    ("gym_fee", "Hoa hồng gym bình quân", 0.2, "%", "Code: 30% (1–3 th) / 20% (6 th) / 15% (12 th). Dùng 20% bình quân, thận trọng"),
    ("members_club", "Số MAU / 1 CLB hoạt động", 60, "người", "Giả định BD"),
    ("club_collect", "Tiền CLB thu qua app / CLB / tháng", 3000000, "VNĐ", "Giả định: 50 TV x 60k phí tháng"),
    ("club_fee", "Phí giao dịch CLB", 0.03, "%", "D37: chốt 3% (đã gồm phí cổng)"),
    ("ticket_rate", "Vé sự kiện / MAU / quý", 0.05, "vé", "Giả định BD"),
    ("ticket_avg", "Giá vé sự kiện trung bình", 250000, "VNĐ", "Giả định: fun run / workshop"),
    ("ticket_fee", "Phí vé sự kiện", 0.03, "%", "payos-client.ts (event_ticket 3%)"),
    ("clubos_price", "Gói Club OS Pro / CLB / tháng (đề xuất mới)", 199000, "VNĐ", "ĐỀ XUẤT: nguồn thu định kỳ, chưa có trong code"),
    ("clubos_adopt", "% CLB trả phí Club OS Pro", 0.1, "%", "Giả định BD"),
    ("clubos_start", "Bắt đầu thu Club OS Pro từ quý số", 5, "quý", "Q1-2028"),
    ("gw_fee", "Phí cổng thanh toán payOS / GMV", 0.01, "%", "Code giả định 1% — cần báo giá payOS"),
    ("gw_borne", "Synesis chịu phí cổng? (1 = có, 0 = đối tác chịu)", 1, "cờ", "Code hiện chưa trừ phí cổng vào ai → giả định Synesis chịu (thận trọng)"),
    ("H", "MARKETING & PHẦN THƯỞNG"),
    ("paid_share", "% user mới đến từ quảng cáo trả phí", 0.4, "%", "Giả định: còn lại từ campus, CLB, giới thiệu"),
    ("cpa", "Chi phí / 1 lượt cài đặt từ quảng cáo (CPI)", 35000, "VNĐ", "Ước tính – cần đối chiếu số Meta/TikTok Ads thật khi chạy thử"),
    ("event_cost", "Chi phí 1 sự kiện campus", 6000000, "VNĐ", "Ước tính: banner, nước, quà, MC sinh viên"),
    ("content_month", "Ngân sách content/KOL nhỏ / tháng", 5000000, "VNĐ", "Ước tính BD"),
    ("redeem_rate", "% MAU đổi quà hiện vật / quý", 0.03, "%", "Sau khi nâng ngưỡng EXP (xem báo cáo SV9)"),
    ("merch_cost", "Giá vốn 1 quà hiện vật (bình, áo...)", 80000, "VNĐ", "Ước tính – cần báo giá xưởng in"),
    ("ship_cost", "Phí giao 1 quà", 30000, "VNĐ", "Ước tính phí GHN/GHTK nội thành"),
    ("cashback", "Cashback chụp hoá đơn gym", 100000, "VNĐ", "D37 trong docs/DECISIONS.md"),
    ("cashback_claim", "% giao dịch gym nhận cashback", 0.3, "%", "Giả định"),
    ("H", "NHÂN SỰ — LƯƠNG GỘP / THÁNG (FTE theo quý ở Gia_dinh)"),
    ("sal_ceo", "CEO / Founder (Phúc)", 10000000, "VNĐ", "Giả định: founder nhận lương thấp năm đầu"),
    ("sal_cto", "CTO / Tech lead (fullstack)", 35000000, "VNĐ", "Tin tuyển dụng TopDev: senior React Native đến 45tr"),
    ("sal_mobile", "Mobile dev (React Native/Expo)", 22000000, "VNĐ", "TopCV/123job: React Native 15–25tr"),
    ("sal_backend", "Backend dev (Postgres/Supabase)", 22000000, "VNĐ", "Tương đương mobile dev"),
    ("sal_devops", "DevOps / Data engineer", 28000000, "VNĐ", "Ước tính thị trường; chỉ cần khi tự vận hành DB"),
    ("sal_design", "UI/UX designer", 15000000, "VNĐ", "Ước tính thị trường"),
    ("sal_bd", "Business Development (B2B gym/HLV/CLB)", 12000000, "VNĐ", "Lương cứng; hoa hồng ở dòng dưới"),
    ("bd_comm", "Hoa hồng BD trên doanh thu hoa hồng đối tác", 0.05, "%", "Giả định chính sách sale"),
    ("sal_mkt", "Marketing / Content", 12000000, "VNĐ", "Ước tính thị trường"),
    ("sal_cs", "CSKH / Vận hành cộng đồng", 9000000, "VNĐ", "Ước tính thị trường"),
    ("sal_intern", "Thực tập sinh (trợ cấp)", 4000000, "VNĐ", "Ước tính; không đóng BHXH"),
    ("bhxh", "BHXH+BHYT+BHTN phần doanh nghiệp", 0.215, "%", "MISA AMIS 2026: DN đóng 21,5% (17% BHXH, 3% BHYT, 1% BHTN, 0,5% TNLĐ)"),
    ("sal_y1", "Hệ số lương Năm 1 so với thị trường", 1.0, "x", "1 = lương thị trường. Hạ xuống (vd 0,5) nếu đội sáng lập nhận lương thấp + cổ phần (ESOP) năm đầu"),
    ("bonus13", "Lương tháng 13 (trích trước)", 1 / 12, "%", "Thông lệ VN"),
    ("H", "THUẾ"),
    ("cit", "Thuế TNDN (DN doanh thu ≤ 3 tỷ)", 0.15, "%", "Luật Thuế TNDN 67/2025/QH15 (hiệu lực 01/10/2025): 15% DT ≤ 3 tỷ; 17% DT 3–50 tỷ"),
    ("cit_cut_2027", "Giảm thuế TNDN phải nộp năm 2027", 0.3, "%", "NQ 43/2026/QH16 + NĐ 398/2026: giảm 30% cho DN DT ≤ 10 tỷ, kỳ 2026–2027 — cần xác nhận với kế toán"),
    ("H", "VỐN"),
    ("open_cash", "Tiền mặt đầu kỳ Q1-2027", 0, "VNĐ", "Vốn góp ghi ở Gia_dinh dòng Gọi vốn"),
]
r = 5
for p in params:
    if p[0] == "H":
        for c in "BCDE":
            ts[f"{c}{r}"].fill = SFILL
        cell(ts, f"B{r}", p[1], BOLD, fill=SFILL)
        r += 1
        continue
    key, label, val, unit, src = p
    cell(ts, f"B{r}", label)
    fmt = PCT if unit == "%" else (VND if unit == "VNĐ" else '#,##0.00;(#,##0.00);"-"')
    cell(ts, f"C{r}", val, BLUE, fmt, fill=YELLOW)
    cell(ts, f"D{r}", unit, SUB)
    cell(ts, f"E{r}", src, SUB, align=WRAP)
    P[key] = f"Tham_so!$C${r}"
    r += 1
# scenario multiplier
cell(ts, f"B{r+1}", "Hệ số users đang áp dụng", BOLD)
cell(ts, f"C{r+1}", f"=INDEX(C{int(P['sc1'].split('$')[-1])}:C{int(P['sc3'].split('$')[-1])},C{int(P['scenario'].split('$')[-1])})", BOLD, '0.00"x"')
P["scmult"] = f"Tham_so!$C${r+1}"
assert P["scenario"] == "Tham_so!$C$6", P["scenario"]

# =====================================================================
# 3. BANG GIA (price book)
# =====================================================================
bg = sheet("Bang_gia", {"A": 3, "B": 12, "C": 40, "D": 22, "E": 26, "F": 12, "G": 8, "H": 22, "I": 16, "J": 60, "K": 12, "L": 24})
cell(bg, "B2", "BẢNG GIÁ PHẦN MỀM & DỊCH VỤ (nguồn thực tế)", TITLE)
cell(bg, "B3", "Giá gốc chữ xanh = nhập theo trang giá. Cột VNĐ = công thức quy đổi theo Tham_so. Ngày kiểm tra = ngày tra cứu web.", SUB)
header_row(bg, 5, {"B": "Mã", "C": "Hạng mục", "D": "Nhà cung cấp", "E": "Gói / SKU", "F": "Giá gốc", "G": "Tiền tệ",
                   "H": "Đơn vị tính", "I": "Giá VNĐ", "J": "Nguồn (URL)", "K": "Ngày kiểm tra", "L": "Độ tin cậy"})
B = {}
OFF, THIRD, EST = "Chính thức", "Bên thứ 3", "Ước tính – cần báo giá"
D = "21/12/2026"
prices = [
    ("H", "HẠ TẦNG — CƠ SỞ DỮ LIỆU & BACKEND"),
    ("supa_pro", "Supabase Pro (tổ chức)", "Supabase", "Pro", 25, "USD", "/tháng", "https://supabase.com/pricing", OFF),
    ("supa_credit", "Supabase — tín dụng compute đi kèm Pro", "Supabase", "Compute credit", 10, "USD", "/tháng", "https://supabase.com/docs/guides/platform/billing-on-supabase", OFF),
    ("supa_mau", "Supabase — MAU vượt 100.000", "Supabase", "Auth MAU overage", 0.00325, "USD", "/MAU/tháng", "https://supabase.com/pricing", THIRD + " – đối chiếu lại"),
    ("supa_egress", "Supabase — egress vượt 250 GB", "Supabase", "Egress overage", 0.09, "USD", "/GB", "https://makerkit.dev/pricing-calculator/supabase", THIRD),
    ("supa_disk", "Supabase — disk DB vượt 8 GB", "Supabase", "Disk overage", 0.125, "USD", "/GB/tháng", "https://makerkit.dev/pricing-calculator/supabase", THIRD),
    ("vercel", "Vercel Pro (host web + API Next.js)", "Vercel", "Pro / seat", 20, "USD", "/seat/tháng", "https://vercel.com/pricing", OFF),
    ("r2", "Cloudflare R2 — lưu ảnh/video (egress miễn phí)", "Cloudflare", "Standard storage", 0.015, "USD", "/GB/tháng (10 GB free)", "https://developers.cloudflare.com/r2/pricing/", OFF),
    ("H", "HẠ TẦNG — BẢN ĐỒ, ĐỊA ĐIỂM, THỜI TIẾT"),
    ("mapbox", "Mapbox Maps SDK mobile (vượt 25.000 MAU)", "Mapbox", "Maps SDK MAU", 2.0, "USD", "/1.000 MAU", "https://www.mapbox.com/pricing/", OFF + " – bậc 25k–125k"),
    ("places", "Google Places Autocomplete (vượt 10.000 lượt)", "Google Maps Platform", "Autocomplete Requests", 2.83, "USD", "/1.000 lượt", "https://developers.google.com/maps/billing-and-pricing/pricing", OFF),
    ("meteo", "Open-Meteo API thương mại", "Open-Meteo", "API Standard (1 triệu lượt)", 29, "EUR", "/tháng", "https://open-meteo.com/en/pricing", THIRD + " – đối chiếu lại"),
    ("H", "XÁC THỰC, THÔNG BÁO, EMAIL, GIÁM SÁT"),
    ("sms", "SMS brandname OTP (eSMS / VNPT)", "eSMS.vn / VNPT", "OTP brandname", 380, "VND", "/SMS", "Đề án SV9 (Phúc cung cấp); API: https://developers.esms.vn", EST),
    ("turnstile", "Cloudflare Turnstile (chống bot OTP)", "Cloudflare", "Free", 0, "USD", "/tháng", "https://www.cloudflare.com/products/turnstile/", OFF),
    ("fcm", "Firebase Cloud Messaging (push notification)", "Google Firebase", "FCM", 0, "USD", "miễn phí", "https://firebase.google.com/pricing", OFF),
    ("resend", "Resend — email giao dịch", "Resend", "Pro 50.000 email", 20, "USD", "/tháng", "https://resend.com/pricing", THIRD),
    ("sentry", "Sentry — theo dõi lỗi app", "Sentry", "Team", 26, "USD", "/tháng (năm)", "https://sentry.io/pricing/", THIRD),
    ("ekyc", "VNPT eKYC — duyệt CCCD huấn luyện viên", "VNPT", "Gói 12 tháng", 9600000, "VND", "/năm", "https://bioid.vnpt.vn/en/price-1", OFF + " – xác nhận gói"),
    ("H", "PHÁT HÀNH APP STORE & CH PLAY"),
    ("apple", "Apple Developer Program", "Apple", "Individual/Organization", 99, "USD", "/năm", "https://developer.apple.com/support/enrollment/", OFF),
    ("gplay", "Google Play Console", "Google", "Đăng ký 1 lần", 25, "USD", "1 lần", "https://support.google.com/googleplay/android-developer/answer/6112435", OFF),
    ("eas", "Expo EAS Build / Submit", "Expo", "Starter", 19, "USD", "/tháng", "https://expo.dev/pricing", OFF),
    ("eas_prod", "Expo EAS Production (khi build nhiều)", "Expo", "Production", 199, "USD", "/tháng", "https://expo.dev/pricing", OFF),
    ("H", "THANH TOÁN"),
    ("payos", "Phí cổng payOS / VietQR", "payOS (PayOS JSC)", "Theo hợp đồng", 0.01, "%", "/GMV", "Giả định trong src/features/payment/payos-client.ts — xin báo giá payOS", EST),
    ("H", "CÔNG CỤ LÀM VIỆC"),
    ("gws", "Google Workspace Business Starter", "Google", "Business Starter", 7, "USD", "/user/tháng", "https://workspace.google.com/pricing", THIRD + " – đối chiếu giá VN"),
    ("github", "GitHub Team", "GitHub", "Team", 4, "USD", "/user/tháng", "https://github.com/pricing", OFF),
    ("figma", "Figma Professional", "Figma", "Full seat", 16, "USD", "/editor/tháng", "https://www.figma.com/pricing/", THIRD + " – đối chiếu lại"),
    ("domain", "Tên miền .vn + .com", "Nhà đăng ký VN", "Năm", 1200000, "VND", "/năm", "Ước tính theo bảng giá nhà đăng ký (Mắt Bão/PA Việt Nam)", EST),
    ("cowork", "Chỗ ngồi coworking TP.HCM", "Coworking", "Hot desk", 2500000, "VND", "/chỗ/tháng", "Ước tính thị trường — cần báo giá (Toong, Dreamplex, UP)", EST),
    ("laptop", "Laptop dev (MacBook Air M-series tương đương)", "Bán lẻ", "1 máy", 25000000, "VND", "/máy", "Ước tính giá bán lẻ (cần cho build iOS)", EST),
    ("testdev", "Thiết bị test (1 iPhone + 1 Android tầm trung)", "Bán lẻ", "Bộ", 15000000, "VND", "/bộ", "Ước tính giá bán lẻ", EST),
    ("H", "PHÁP LÝ — THÀNH LẬP DOANH NGHIỆP"),
    ("setup_co", "Dịch vụ thành lập công ty TNHH trọn gói", "Luật Việt An (ví dụ)", "Trọn gói", 1990000, "VND", "1 lần", "https://luatvietan.vn/chi-phi-thanh-lap-cong-ty.html", THIRD),
    ("cks", "Chữ ký số (token) 3 năm", "VNPT-CA / Viettel-CA", "3 năm", 2500000, "VND", "/3 năm", "https://amis.misa.vn/136043/chi-phi-khi-thanh-lap-doanh-nghiep/ (khoảng 2–3 triệu)", THIRD),
    ("seal", "Khắc dấu", "Dịch vụ", "1 con dấu", 400000, "VND", "1 lần", "https://aztax.com.vn/chi-phi-thanh-lap-doanh-nghiep/ (300–500k)", THIRD),
    ("einvoice", "Hoá đơn điện tử (gói đầu)", "MISA meInvoice / Viettel", "Gói ~300 HĐ", 1000000, "VND", "1 lần", "Ước tính — cần báo giá nhà cung cấp", EST),
]
r = 6
for p in prices:
    if p[0] == "H":
        for c in "BCDEFGHIJKL":
            bg[f"{c}{r}"].fill = SFILL
        cell(bg, f"B{r}", p[1], BOLD, fill=SFILL)
        r += 1
        continue
    key, item, vendor, plan, val, cur, unit, src, rel = p
    cell(bg, f"B{r}", key, SUB)
    cell(bg, f"C{r}", item)
    cell(bg, f"D{r}", vendor)
    cell(bg, f"E{r}", plan)
    cell(bg, f"F{r}", val, BLUE, '#,##0.00###;(#,##0.00###);"-"' if cur != "%" else PCT, fill=YELLOW if rel == EST else None)
    cell(bg, f"G{r}", cur)
    cell(bg, f"H{r}", unit, SUB)
    if cur == "%":
        cell(bg, f"I{r}", f"=F{r}", BLACK, PCT)
    else:
        cell(bg, f"I{r}", f'=IF(G{r}="USD",F{r}*{P["fx_usd"]},IF(G{r}="EUR",F{r}*{P["fx_eur"]},F{r}))', BLACK, VND)
    cell(bg, f"J{r}", src, SUB, align=WRAP)
    cell(bg, f"K{r}", D, SUB)
    cell(bg, f"L{r}", rel, SUB, fill=YELLOW if rel == EST else None, align=WRAP)
    B[key] = f"Bang_gia!$I${r}"
    r += 1

# Supabase compute tier table
r += 1
cell(bg, f"B{r}", "BẢNG BẬC COMPUTE SUPABASE (Senior dev chọn bậc theo MAU)", BOLD)
r += 1
header_row(bg, r, {"B": "Từ MAU", "C": "Bậc compute", "D": "Giá (USD/tháng)", "E": "Giá VNĐ", "J": "Nguồn"})
r += 1
tiers = [(0, "Micro", 10), (10000, "Small", 15), (30000, "Medium", 60), (80000, "Large", 110),
         (150000, "XL", 210), (300000, "2XL", 410), (600000, "4XL", 960)]
t0 = r
for th, name, usd in tiers:
    cell(bg, f"B{r}", th, BLUE, NUM, fill=YELLOW)
    cell(bg, f"C{r}", name)
    cell(bg, f"D{r}", usd, BLUE, USD)
    cell(bg, f"E{r}", f"=D{r}*{P['fx_usd']}", BLACK, VND)
    cell(bg, f"J{r}", "Giá: https://supabase.com/docs/guides/platform/compute-and-disk · Ngưỡng MAU: ước tính của Senior dev, cần load test", SUB, align=WRAP)
    r += 1
t1 = r - 1
TIER_TH = f"Bang_gia!$B${t0}:$B${t1}"
TIER_VND = f"Bang_gia!$E${t0}:$E${t1}"
bg.freeze_panes = "C6"

# =====================================================================
# 4. GIA DINH (quarterly drivers)
# =====================================================================
gd = sheet("Gia_dinh", {"A": 46, "B": 22, **{c: 13 for c in QL}, **{L(c): 15 for c in YCOLS}, L(NOTE): 50})
cell(gd, "A1", "GIẢ ĐỊNH THEO QUÝ (ô vàng = nhập)", TITLE)
q_header(gd, 3)
G = {}
r = 4
FUNDING = [400e6, 0, 0, 0, 1500e6] + [0] * 15
section(gd, r, "NGƯỜI DÙNG"); r += 1
base_users = [800, 2500, 5500, 9000, 14000, 20000, 28000, 38000, 50000, 64000, 80000, 100000, 118000, 136000, 155000, 175000, 196000, 218000, 240000, 262000]
G["users_base"] = qrow(gd, r, "Người dùng đăng ký lũy kế — kịch bản cơ sở", "người", lambda c, i: base_users[i], NUM, kind="stock", inputs=True,
                       note="Giả định BD: Q1 ra mắt 3–5 cụm trường (FTU, Bình Thạnh, Thủ Đức); Năm 3 mở Hà Nội. CẦN PHÚC XÁC NHẬN."); r += 1
G["mau_pct"] = qrow(gd, r, "Tỷ lệ MAU / người dùng lũy kế", "%", lambda c, i: [0.5, 0.45, 0.42, 0.4][min(i, 3)], PCT, kind="avg", inputs=True,
                    note="App thể thao giữ chân ~35–45% sau vài quý — giả định"); r += 1
G["users"] = qrow(gd, r, "Người dùng lũy kế (theo kịch bản)", "người", lambda c, i: f"=ROUND({c}{G['users_base']}*{P['scmult']},0)", NUM, kind="stock"); r += 1
G["new"] = qrow(gd, r, "Người dùng mới trong quý", "người",
                lambda c, i: f"={c}{G['users']}" if i == 0 else f"=MAX(0,{c}{G['users']}-{QL[i-1]}{G['users']})", NUM); r += 1
G["mau"] = qrow(gd, r, "MAU (người dùng hoạt động/tháng)", "người", lambda c, i: f"=ROUND({c}{G['users']}*{c}{G['mau_pct']},0)", NUM, kind="avg", bold=True); r += 1
G["cover"] = qrow(gd, r, "Hệ số phủ đối tác (HLV/gym đã ký)", "0–100%", lambda c, i: ([0.15, 0.3, 0.45, 0.6, 0.7, 0.8, 0.85, 0.9] + [1] * 12)[i], PCT, kind="avg", inputs=True,
                  note="Doanh thu marketplace phụ thuộc số đối tác BD ký được"); r += 1
r += 1
section(gd, r, "NHÂN SỰ (FTE: 1 = toàn thời gian, 0,5 = bán thời gian)"); r += 1
roles = [
    ("ceo", "CEO / Founder", [1] * 12, 1, "G&A"),
    ("cto", "CTO / Tech lead", [0.5, 0.5, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1], 1, "R&D"),
    ("mobile", "Mobile dev (React Native/Expo)", [0.5, 1, 1, 1, 1, 1, 2, 2, 2, 2, 2, 2], 1, "R&D"),
    ("backend", "Backend dev", [0.5, 0.5, 0.5, 1, 1, 1, 1, 1, 2, 2, 2, 2], 1, "R&D"),
    ("devops", "DevOps / Data engineer", [0, 0, 0, 0, 0, 0, 0, 0, 0.5, 0.5, 1, 1], 1, "R&D"),
    ("design", "UI/UX designer", [0.5, 0.5, 0.5, 0.5, 1, 1, 1, 1, 1, 1, 1, 1], 1, "R&D"),
    ("bd", "Business Development", [0.5, 1, 1, 1, 1, 2, 2, 2, 2, 3, 3, 3], 1, "S&M"),
    ("mkt", "Marketing / Content", [0.5, 0.5, 1, 1, 1, 1, 1, 2, 2, 2, 2, 2], 1, "S&M"),
    ("cs", "CSKH / Vận hành cộng đồng", [0, 0.5, 0.5, 0.5, 1, 1, 1, 1, 2, 2, 2, 2], 1, "G&A"),
    ("intern", "Thực tập sinh", [2, 2, 2, 2, 2, 2, 3, 3, 3, 3, 3, 3], 0, "S&M"),
]
ROLE_ROWS = {}
EXT = {"ceo": (1, 1), "cto": (1, 1), "mobile": (2, 3), "backend": (2, 2), "devops": (1, 1), "design": (1, 2), "bd": (4, 4), "mkt": (2, 3), "cs": (3, 3), "intern": (3, 3)}
roles = [(k, l, f + [EXT[k][0]] * 4 + [EXT[k][1]] * 4, b, g) for k, l, f, b, g in roles]
for key, label, fte, bh, grp in roles:
    ROLE_ROWS[key] = (qrow(gd, r, f"FTE — {label}", f"FTE · {grp}", lambda c, i, f=fte: f[i], '0.0;(0.0);"-"', kind="avg", inputs=True,
                           note="Đóng BHXH" if bh else "Không đóng BHXH (trợ cấp)"), bh, grp)
    r += 1
G["fte_total"] = qrow(gd, r, "Tổng FTE", "FTE", lambda c, i: f"=SUM({c}{ROLE_ROWS['ceo'][0]}:{c}{ROLE_ROWS['intern'][0]})", '0.0;(0.0);"-"', kind="avg", bold=True); r += 1
G["dev_seats"] = qrow(gd, r, "Số seat kỹ thuật (Vercel/GitHub)", "seat",
                      lambda c, i: f"=MAX(1,ROUNDUP({c}{ROLE_ROWS['cto'][0]}+{c}{ROLE_ROWS['mobile'][0]}+{c}{ROLE_ROWS['backend'][0]}+{c}{ROLE_ROWS['devops'][0]},0))", NUM, kind="avg"); r += 1
G["office"] = qrow(gd, r, "Thuê coworking? (1 = có)", "cờ", lambda c, i: 0 if i < 2 else 1, NUM, kind="none", inputs=True, note="2 quý đầu làm từ xa / thư viện trường"); r += 1
r += 1
section(gd, r, "MARKETING, VỐN, TÀI TRỢ"); r += 1
G["events"] = qrow(gd, r, "Số sự kiện campus / quý", "sự kiện", lambda c, i: [3, 4, 4, 3, 5, 5, 6, 5, 6, 6, 8, 6, 8, 8, 9, 8, 9, 9, 10, 9][i], NUM, inputs=True); r += 1
G["sponsor"] = qrow(gd, r, "Tài trợ nhãn hàng (thể thao, dinh dưỡng)", "VNĐ", lambda c, i: [0, 0, 0, 10e6, 20e6, 30e6, 40e6, 50e6, 70e6, 90e6, 110e6, 130e6, 150e6, 170e6, 190e6, 210e6, 230e6, 250e6, 270e6, 300e6][i], VND, inputs=True,
                    note="Theo bộ lọc nhãn hàng D37; cần MAU đủ lớn mới bán được"); r += 1
G["funding"] = qrow(gd, r, "Vốn góp / gọi vốn nhận trong quý", "VNĐ", lambda c, i: FUNDING[i], VND, inputs=True,
                    note="Giả định: 400tr vốn sáng lập + 1,5 tỷ vòng angel/pre-seed Q1-2028. CẦN PHÚC XÁC NHẬN."); r += 1
G["pentest"] = qrow(gd, r, "Pentest định kỳ trong quý? (1 = có)", "cờ", lambda c, i: 1 if (i > 0 and i % 4 == 0) else 0, NUM, kind="none", inputs=True,
                    note="Lần 1 trước launch nằm ở Chi_phi_ban_dau; định kỳ hằng năm"); r += 1
G["eas_prod"] = qrow(gd, r, "Dùng Expo EAS Production? (1 = có)", "cờ", lambda c, i: 1 if i >= 8 else 0, NUM, kind="none", inputs=True); r += 1


def gref(key, col):
    return f"Gia_dinh!{col}${G[key]}"


# =====================================================================
# 5. OUTSOURCE (pricing table for outsourced services)
# =====================================================================
osr = sheet("Outsource", {"A": 3, "B": 44, "C": 28, "D": 16, "E": 16, "F": 16, "G": 14, "H": 62})
cell(osr, "B2", "DỊCH VỤ THUÊ NGOÀI (OUTSOURCE)", TITLE)
cell(osr, "B3", "Không có bảng giá công khai → khoảng giá ước tính để lập ngân sách. Trước khi chốt: xin ≥ 3 báo giá theo đúng phạm vi.", SUB)
header_row(osr, 5, {"B": "Dịch vụ", "C": "Đơn vị gợi ý", "D": "Thấp (VNĐ)", "E": "Cao (VNĐ)", "F": "Dùng trong mô hình", "G": "Tần suất", "H": "Phạm vi công việc / nguồn"})
O = {}
outs = [
    ("H", "PHÁP LÝ & DỮ LIỆU CÁ NHÂN"),
    ("o_dpia", "Gói tuân thủ Luật BVDLCN 2025: chính sách quyền riêng tư, đồng ý theo mục đích, DPIA", "Công ty luật VN (Việt An, Minh Khuê) hoặc Big4 (KPMG/PwC)", 30e6, 80e6, 45e6, "1 lần",
     "Hồ sơ đánh giá tác động xử lý DLCN theo Điều 21 Luật 91/2025/QH15 & NĐ 356/2025. Dịch vụ: https://luatvietan.vn/tu-van-danh-gia-tac-dong-xu-ly-du-lieu-ca-nhan.html · https://kpmg.com/vn/vi/services/legal/personal-data-protection-services.html"),
    ("o_transfer", "Hồ sơ đánh giá tác động chuyển DLCN ra nước ngoài (Supabase/AWS Singapore)", "Công ty luật", 15e6, 40e6, 20e6, "1 lần",
     "Bắt buộc khi máy chủ đặt ngoài VN. Tránh được nếu chọn cloud trong nước (xem So_sanh_CSDL)"),
    ("o_dpa", "Thoả thuận xử lý dữ liệu (DPA) với nhà cung cấp & đối tác", "Công ty luật", 5e6, 15e6, 8e6, "1 lần", "https://luatvietan.vn/dich-vu-soan-thao-thoa-thuan-xu-ly-du-lieu-ca-nhan-dpa.html"),
    ("o_terms", "Điều khoản sử dụng + hợp đồng mẫu đối tác (gym, HLV, CLB)", "Luật sư doanh nghiệp", 10e6, 25e6, 15e6, "1 lần", "Hợp đồng hoa hồng, chống 'ém khách', chính sách huỷ, giới hạn trách nhiệm chấn thương"),
    ("o_payment", "Tư vấn mô hình thu hộ/chia tiền theo NĐ 52/2024 (TMĐT, trung gian thanh toán)", "Luật sư fintech", 8e6, 20e6, 10e6, "1 lần", "Xác định Synesis có được nhận tiền rồi chi lại cho đối tác không"),
    ("o_shareholder", "Thoả thuận cổ đông / cơ cấu vốn trước khi gọi vốn", "Luật sư doanh nghiệp", 10e6, 30e6, 15e6, "1 lần (trước vòng vốn)", "Vesting founder, quyền nhà đầu tư"),
    ("o_trademark", "Đăng ký nhãn hiệu 'Synesis' (2 nhóm: 9 phần mềm, 41 thể thao)", "Đại diện SHCN", 5e6, 10e6, 7e6, "1 lần", "Nộp Cục Sở hữu trí tuệ (ipvietnam.gov.vn) qua đại diện"),
    ("o_retainer", "Luật sư thường trực (retainer) từ Năm 2", "Công ty luật", 5e6, 15e6, 6e6, "/tháng", "Trả lời hợp đồng đối tác, khiếu nại người dùng"),
    ("H", "TÀI CHÍNH - KẾ TOÁN"),
    ("o_account", "Dịch vụ kế toán - thuế trọn gói (DN nhỏ)", "Công ty dịch vụ kế toán", 1.5e6, 4e6, 2.5e6, "/tháng", "Kê khai thuế, BHXH, BCTC năm — cần báo giá"),
    ("o_audit", "Kiểm toán BCTC (khi nhà đầu tư yêu cầu)", "Công ty kiểm toán nhỏ", 20e6, 50e6, 30e6, "/năm (từ Năm 3)", "Không bắt buộc với TNHH nhỏ; nhà đầu tư thường yêu cầu"),
    ("H", "KỸ THUẬT & BẢO MẬT"),
    ("o_pentest", "Kiểm thử xâm nhập (pentest) web + app + API thanh toán", "Đơn vị bảo mật VN", 30e6, 80e6, 40e6, "Trước launch + hằng năm", "Bắt buộc trước khi nhận tiền thật (lỗ hổng webhook đã nêu trong báo cáo SV9)"),
    ("o_qa", "Kiểm thử trên thiết bị thật (QA outsource) trước khi lên store", "QA freelancer / agency", 5e6, 15e6, 8e6, "1 lần", "Test iOS/Android nhiều đời máy, duyệt store"),
    ("o_agency_app", "PHƯƠNG ÁN THAY THẾ: thuê agency đóng gói native (nếu không tự làm)", "Agency mobile VN", 80e6, 250e6, 0, "1 lần",
     "Mặc định = 0 vì đội tự làm bằng Capacitor/Expo. Nhập số > 0 nếu thuê ngoài"),
    ("H", "MARKETING"),
    ("o_aso", "Ảnh, video, mô tả cho store (ASO)", "Freelancer thiết kế", 3e6, 10e6, 6e6, "1 lần", "Ảnh chụp màn hình, video preview, từ khoá"),
    ("o_agency_mkt", "Agency chạy quảng cáo (tuỳ chọn, từ Năm 2)", "Agency performance", 5e6, 15e6, 0, "/tháng", "Mặc định 0 = tự chạy. Nhập số nếu thuê"),
]
r = 6
for p in outs:
    if p[0] == "H":
        for c in "BCDEFGH":
            osr[f"{c}{r}"].fill = SFILL
        cell(osr, f"B{r}", p[1], BOLD, fill=SFILL)
        r += 1
        continue
    key, name, who, lo, hi, use, freq, note = p
    cell(osr, f"B{r}", name, align=WRAP)
    cell(osr, f"C{r}", who, SUB, align=WRAP)
    cell(osr, f"D{r}", lo, BLUE, VND)
    cell(osr, f"E{r}", hi, BLUE, VND)
    cell(osr, f"F{r}", use, BLUE, VND, fill=YELLOW)
    cell(osr, f"G{r}", freq, SUB)
    cell(osr, f"H{r}", note, SUB, align=WRAP)
    O[key] = f"Outsource!$F${r}"
    r += 1

# =====================================================================
# 6. CHI PHI BAN DAU
# =====================================================================
cb = sheet("Chi_phi_ban_dau", {"A": 3, "B": 52, "C": 10, "D": 12, "E": 16, "F": 16, "G": 14, "H": 50})
cell(cb, "B2", "CHI PHÍ KHỞI TẠO & PHÁT HÀNH LÊN STORE", TITLE)
cell(cb, "B3", "Loại: CP = chi phí ghi vào P/L quý phát sinh · TS = tài sản (CAPEX) khấu hao 12 quý. Quý phát sinh: 1 = Q1-2027.", SUB)
header_row(cb, 5, {"B": "Hạng mục", "C": "Số lượng", "D": "Loại", "E": "Đơn giá (VNĐ)", "F": "Thành tiền (VNĐ)", "G": "Quý phát sinh", "H": "Nguồn"})
setup = [
    ("H", "THÀNH LẬP DOANH NGHIỆP"),
    ("Dịch vụ thành lập công ty TNHH trọn gói", 1, "CP", f"={B['setup_co']}", 1, "Bang_gia"),
    ("Chữ ký số 3 năm", 1, "CP", f"={B['cks']}", 1, "Bang_gia"),
    ("Khắc dấu", 1, "CP", f"={B['seal']}", 1, "Bang_gia"),
    ("Hoá đơn điện tử gói đầu", 1, "CP", f"={B['einvoice']}", 1, "Bang_gia"),
    ("Đăng ký nhãn hiệu Synesis", 1, "CP", f"={O['o_trademark']}", 1, "Outsource"),
    ("H", "PHÁP LÝ & DỮ LIỆU"),
    ("Gói tuân thủ Luật BVDLCN (chính sách, DPIA)", 1, "CP", f"={O['o_dpia']}", 1, "Outsource"),
    ("Hồ sơ chuyển dữ liệu ra nước ngoài", 1, "CP", f"={O['o_transfer']}", 1, "Outsource"),
    ("DPA với nhà cung cấp & đối tác", 1, "CP", f"={O['o_dpa']}", 1, "Outsource"),
    ("Điều khoản + hợp đồng mẫu đối tác", 1, "CP", f"={O['o_terms']}", 1, "Outsource"),
    ("Tư vấn mô hình thu hộ NĐ 52/2024", 1, "CP", f"={O['o_payment']}", 1, "Outsource"),
    ("Thoả thuận cổ đông trước vòng vốn", 1, "CP", f"={O['o_shareholder']}", 4, "Outsource"),
    ("H", "PHÁT HÀNH APP STORE & CH PLAY"),
    ("Google Play Console (1 lần)", 1, "CP", f"={B['gplay']}", 1, "Bang_gia (phí Apple 99 USD/năm nằm ở OPEX)"),
    ("Thuê agency đóng gói native (phương án thay thế)", 1, "CP", f"={O['o_agency_app']}", 1, "Outsource — mặc định 0"),
    ("QA trên thiết bị thật trước khi lên store", 1, "CP", f"={O['o_qa']}", 1, "Outsource"),
    ("Ảnh/video/mô tả store (ASO)", 1, "CP", f"={O['o_aso']}", 1, "Outsource"),
    ("Pentest trước khi launch & nhận tiền thật", 1, "CP", f"={O['o_pentest']}", 1, "Outsource"),
    ("H", "THIẾT BỊ (CAPEX)"),
    ("Laptop dev (cần Mac để build iOS)", 2, "TS", f"={B['laptop']}", 1, "Bang_gia"),
    ("Thiết bị test iPhone + Android", 1, "TS", f"={B['testdev']}", 1, "Bang_gia"),
    ("Laptop bổ sung khi tuyển thêm dev", 2, "TS", f"={B['laptop']}", 7, "Bang_gia"),
]
r = 6
first_item = None
for p in setup:
    if p[0] == "H":
        for c in "BCDEFGH":
            cb[f"{c}{r}"].fill = SFILL
        cell(cb, f"B{r}", p[1], BOLD, fill=SFILL)
        r += 1
        continue
    name, qty, typ, price, q, src = p
    first_item = first_item or r
    cell(cb, f"B{r}", name)
    cell(cb, f"C{r}", qty, BLUE, NUM)
    cell(cb, f"D{r}", typ, BLUE)
    cell(cb, f"E{r}", price, GREEN, VND)
    cell(cb, f"F{r}", f"=C{r}*E{r}", BLACK, VND)
    cell(cb, f"G{r}", q, BLUE, NUM, fill=YELLOW)
    cell(cb, f"H{r}", src, SUB)
    r += 1
last_item = r - 1
CB_F = f"Chi_phi_ban_dau!$F${first_item}:$F${last_item}"
CB_D = f"Chi_phi_ban_dau!$D${first_item}:$D${last_item}"
CB_G = f"Chi_phi_ban_dau!$G${first_item}:$G${last_item}"
r += 1
cell(cb, f"B{r}", "Tổng chi phí khởi tạo (CP)", BOLD)
cell(cb, f"F{r}", f'=SUMIFS(F{first_item}:F{last_item},D{first_item}:D{last_item},"CP")', BOLD, VND)
r += 1
cell(cb, f"B{r}", "Tổng CAPEX thiết bị (TS)", BOLD)
cell(cb, f"F{r}", f'=SUMIFS(F{first_item}:F{last_item},D{first_item}:D{last_item},"TS")', BOLD, VND)
r += 1
cell(cb, f"B{r}", "TỔNG CẦN CHUẨN BỊ TRƯỚC LAUNCH (quý 1)", BOLD)
cell(cb, f"F{r}", f"=SUMIFS(F{first_item}:F{last_item},G{first_item}:G{last_item},1)", BOLD, VND, fill=SFILL)
cb.freeze_panes = "C6"

# =====================================================================
# 7. OPEX_Quy
# =====================================================================
op = sheet("OPEX_Quy", {"A": 48, "B": 30, **{c: 13 for c in QL}, **{L(c): 15 for c in YCOLS}, L(NOTE): 60})
cell(op, "A1", "CHI PHÍ VẬN HÀNH THEO QUÝ (VNĐ)", TITLE)
cell(op, "A2", "Hạ tầng tính theo người dùng (MAU) × bảng giá. Mỗi dòng ghi rõ công thức ở cột B.", SUB)
q_header(op, 4)
X = {}
r = 5


def mau(c):
    return f"Gia_dinh!{c}${G['mau']}"


section(op, r, "A. HẠ TẦNG CLOUD (Giá vốn — COGS)"); r += 1
X["supa_plan"] = qrow(op, r, "Supabase Pro", "3 × 25 USD", lambda c, i: f"=3*{B['supa_pro']}", note="https://supabase.com/pricing"); r += 1
X["supa_comp"] = qrow(op, r, "Supabase compute (trừ 10 USD tín dụng)", "bậc theo MAU",
                      lambda c, i: f"=3*MAX(0,INDEX({TIER_VND},MATCH({mau(c)},{TIER_TH},1))-{B['supa_credit']})", note="Bảng bậc ở Bang_gia"); r += 1
X["supa_mau"] = qrow(op, r, "Supabase MAU vượt 100k", "(MAU−100k) × đơn giá", lambda c, i: f"=3*MAX(0,{mau(c)}-100000)*{B['supa_mau']}"); r += 1
X["supa_egr"] = qrow(op, r, "Supabase egress vượt 250 GB", "MAU × GB/MAU", lambda c, i: f"=3*MAX(0,{mau(c)}*{P['egress_gb']}-250)*{B['supa_egress']}"); r += 1
X["supa_disk"] = qrow(op, r, "Supabase disk vượt 8 GB", "users × MB/user", lambda c, i: f"=3*MAX(0,Gia_dinh!{c}${G['users']}*{P['db_mb']}/1000-8)*{B['supa_disk']}"); r += 1
X["vercel"] = qrow(op, r, "Vercel Pro (web + API)", "seat × 20 USD", lambda c, i: f"=3*Gia_dinh!{c}${G['dev_seats']}*{B['vercel']}", note="https://vercel.com/pricing"); r += 1
X["r2"] = qrow(op, r, "Cloudflare R2 ảnh/video", "(users × GB − 10) × giá", lambda c, i: f"=3*MAX(0,Gia_dinh!{c}${G['users']}*{P['media_gb']}-10)*{B['r2']}", note="Egress R2 miễn phí"); r += 1
X["mapbox"] = qrow(op, r, "Mapbox bản đồ mobile", "(MAU×%map − 25k)/1000 × 2 USD", lambda c, i: f"=3*MAX(0,{mau(c)}*{P['map_share']}-25000)/1000*{B['mapbox']}",
                    note="Thay cho tile Google đang dùng trái phép trong code"); r += 1
X["places"] = qrow(op, r, "Google Places tìm địa điểm", "(MAU×lượt − 10k)/1000 × 2,83 USD", lambda c, i: f"=3*MAX(0,{mau(c)}*{P['places_req']}-10000)/1000*{B['places']}"); r += 1
X["meteo"] = qrow(op, r, "Open-Meteo thương mại", "3 × 29 EUR", lambda c, i: f"=3*{B['meteo']}"); r += 1
X["sms"] = qrow(op, r, "SMS OTP brandname", "(user mới×1,5 + MAU×0,15×3) × 380đ",
                 lambda c, i: f"=(Gia_dinh!{c}${G['new']}*{P['sms_signup']}+{mau(c)}*{P['sms_relogin']}*3)*{B['sms']}", note="Giá 380đ từ Đề án SV9 — cần báo giá eSMS"); r += 1
X["email"] = qrow(op, r, "Resend email giao dịch", "3 × 20 USD", lambda c, i: f"=3*{B['resend']}"); r += 1
X["push"] = qrow(op, r, "Push notification (FCM) + Turnstile", "miễn phí", lambda c, i: f"=3*({B['fcm']}+{B['turnstile']})"); r += 1
X["ekyc"] = qrow(op, r, "VNPT eKYC duyệt HLV", "gói năm / 4", lambda c, i: f"={B['ekyc']}/4"); r += 1
X["infra"] = qrow(op, r, "Tổng hạ tầng cloud", "", lambda c, i: f"=SUM({c}{X['supa_plan']}:{c}{X['ekyc']})", bold=True); r += 1
r += 1
section(op, r, "B. CÔNG CỤ PHÁT TRIỂN & PHÁT HÀNH STORE (R&D)"); r += 1
X["apple"] = qrow(op, r, "Apple Developer Program", "99 USD / 4", lambda c, i: f"={B['apple']}/4", note="Gia hạn hằng năm"); r += 1
X["eas"] = qrow(op, r, "Expo EAS (build & submit app)", "Starter → Production", lambda c, i: f"=3*IF(Gia_dinh!{c}${G['eas_prod']}=1,{B['eas_prod']},{B['eas']})"); r += 1
X["sentry"] = qrow(op, r, "Sentry theo dõi lỗi", "3 × 26 USD", lambda c, i: f"=3*{B['sentry']}"); r += 1
X["github"] = qrow(op, r, "GitHub Team", "seat × 4 USD", lambda c, i: f"=3*Gia_dinh!{c}${G['dev_seats']}*{B['github']}"); r += 1
X["figma"] = qrow(op, r, "Figma Professional", "1 seat thiết kế", lambda c, i: f"=3*{B['figma']}"); r += 1
X["tools_rd"] = qrow(op, r, "Tổng công cụ R&D", "", lambda c, i: f"=SUM({c}{X['apple']}:{c}{X['figma']})", bold=True); r += 1
r += 1
section(op, r, "C. NHÂN SỰ (lương × FTE × 3 tháng × (1 + BHXH 21,5% + tháng 13))"); r += 1
sal_key = {"ceo": "sal_ceo", "cto": "sal_cto", "mobile": "sal_mobile", "backend": "sal_backend", "devops": "sal_devops", "design": "sal_design",
           "bd": "sal_bd", "mkt": "sal_mkt", "cs": "sal_cs", "intern": "sal_intern"}
PEOPLE = {"R&D": [], "S&M": [], "G&A": []}
for key, label, fte, bh, grp in roles:
    rr, bh, grp = ROLE_ROWS[key]
    mult = f"(1+{P['bhxh']}+{P['bonus13']})" if bh else "1"
    X[f"p_{key}"] = qrow(op, r, label, grp, lambda c, i, rr=rr, sk=sal_key[key], m=mult, k=key: f"=Gia_dinh!{c}${rr}*{P[sk]}*3*{m}" + (f"*{P['sal_y1']}" if i < 4 and k != "intern" else ""))
    PEOPLE[grp].append(r)
    r += 1
X["p_bdcomm"] = r  # filled after revenue sheet exists (needs revenue ref)
PEOPLE["S&M"].append(r)
r += 1
X["people"] = qrow(op, r, "Tổng nhân sự", "", lambda c, i: f"=SUM({c}{X['p_ceo']}:{c}{X['p_bdcomm']})", bold=True); r += 1
r += 1
section(op, r, "D. MARKETING, PHẦN THƯỞNG & KHUYẾN KHÍCH (S&M)"); r += 1
X["ads"] = qrow(op, r, "Quảng cáo cài app (Meta/TikTok/Google)", "user mới × % trả phí × CPI",
                lambda c, i: f"=Gia_dinh!{c}${G['new']}*{P['paid_share']}*{P['cpa']}"); r += 1
X["events"] = qrow(op, r, "Sự kiện campus", "số sự kiện × chi phí", lambda c, i: f"=Gia_dinh!{c}${G['events']}*{P['event_cost']}"); r += 1
X["content"] = qrow(op, r, "Content / KOL nhỏ", "3 × ngân sách tháng", lambda c, i: f"=3*{P['content_month']}"); r += 1
X["agency_mkt"] = qrow(op, r, "Agency quảng cáo (tuỳ chọn, từ Năm 2)", "3 × phí tháng", lambda c, i: "=0" if i < 4 else f"=3*{O['o_agency_mkt']}"); r += 1
X["rewards"] = qrow(op, r, "Quà hiện vật đổi EXP", "MAU × % đổi × (giá vốn + ship)",
                    lambda c, i: f"={mau(c)}*{P['redeem_rate']}*({P['merch_cost']}+{P['ship_cost']})", note="Rủi ro lớn nhất trong báo cáo SV9 — đã giới hạn bằng tỷ lệ đổi"); r += 1
X["cashback_row"] = r; r += 1  # filled after revenue (needs gym buyers)
X["mkt"] = qrow(op, r, "Tổng marketing & phần thưởng", "", lambda c, i: f"=SUM({c}{X['ads']}:{c}{X['cashback_row']})", bold=True); r += 1
r += 1
section(op, r, "E. THUÊ NGOÀI & HÀNH CHÍNH (G&A)"); r += 1
X["account"] = qrow(op, r, "Kế toán - thuế trọn gói", "3 × phí tháng", lambda c, i: f"=3*{O['o_account']}"); r += 1
X["retainer"] = qrow(op, r, "Luật sư thường trực (từ Năm 2)", "3 × phí tháng", lambda c, i: "=0" if i < 4 else f"=3*{O['o_retainer']}"); r += 1
X["pentest"] = qrow(op, r, "Pentest định kỳ", "theo cờ ở Gia_dinh", lambda c, i: f"=Gia_dinh!{c}${G['pentest']}*{O['o_pentest']}"); r += 1
X["audit"] = qrow(op, r, "Kiểm toán BCTC (từ Năm 3)", "Q4 mỗi năm từ 2029", lambda c, i: f"={O['o_audit']}" if (i >= 11 and i % 4 == 3) else "=0"); r += 1
X["gws"] = qrow(op, r, "Google Workspace", "FTE (làm tròn lên) × 7 USD", lambda c, i: f"=3*ROUNDUP(Gia_dinh!{c}${G['fte_total']},0)*{B['gws']}"); r += 1
X["office"] = qrow(op, r, "Coworking", "FTE (trừ TTS) × giá chỗ",
                   lambda c, i: f"=3*Gia_dinh!{c}${G['office']}*ROUNDUP(Gia_dinh!{c}${G['fte_total']}-Gia_dinh!{c}${ROLE_ROWS['intern'][0]},0)*{B['cowork']}"); r += 1
X["domain"] = qrow(op, r, "Tên miền", "năm / 4", lambda c, i: f"={B['domain']}/4"); r += 1
X["setup_exp"] = qrow(op, r, "Chi phí khởi tạo (CP) phát sinh trong quý", "từ Chi_phi_ban_dau",
                      lambda c, i: f'=SUMIFS({CB_F},{CB_D},"CP",{CB_G},{i+1})', font=GREEN); r += 1
X["ga_sub"] = qrow(op, r, "Cộng G&A trước dự phòng", "", lambda c, i: f"=SUM({c}{X['account']}:{c}{X['setup_exp']})"); r += 1
X["contingency"] = qrow(op, r, "Dự phòng phát sinh (5% tổng OPEX trừ khởi tạo)", "5%",
                        lambda c, i: f"=0.05*({c}{X['infra']}+{c}{X['tools_rd']}+{c}{X['people']}+{c}{X['mkt']}+{c}{X['ga_sub']}-{c}{X['setup_exp']})"); r += 1
X["ga"] = qrow(op, r, "Tổng thuê ngoài & hành chính", "", lambda c, i: f"={c}{X['ga_sub']}+{c}{X['contingency']}", bold=True); r += 1
r += 1
X["total"] = qrow(op, r, "TỔNG CHI PHÍ VẬN HÀNH (OPEX)", "", lambda c, i: f"={c}{X['infra']}+{c}{X['tools_rd']}+{c}{X['people']}+{c}{X['mkt']}+{c}{X['ga']}", bold=True); r += 1
r += 1
section(op, r, "F. CHỈ SỐ THEO NGƯỜI DÙNG"); r += 1
X["mau_link"] = qrow(op, r, "MAU", "người", lambda c, i: f"={mau(c)}", NUM, font=GREEN, kind="avg"); r += 1
X["infra_mau"] = qrow(op, r, "Chi phí hạ tầng / MAU / tháng", "VNĐ", lambda c, i: f"=IF({c}{X['mau_link']}>0,{c}{X['infra']}/3/{c}{X['mau_link']},0)", kind="none"); r += 1
X["opex_mau"] = qrow(op, r, "Tổng OPEX / MAU / tháng", "VNĐ", lambda c, i: f"=IF({c}{X['mau_link']}>0,{c}{X['total']}/3/{c}{X['mau_link']},0)", kind="none"); r += 1
X["cac"] = qrow(op, r, "CAC (marketing trả phí + sự kiện) / user mới", "VNĐ",
                lambda c, i: f"=IF(Gia_dinh!{c}${G['new']}>0,({c}{X['ads']}+{c}{X['events']}+{c}{X['content']}+{c}{X['agency_mkt']})/Gia_dinh!{c}${G['new']},0)", kind="none"); r += 1
# year ratios for per-user rows
for key, num in (("infra_mau", "infra"), ("opex_mau", "total")):
    rr = X[key]
    for j, col in enumerate(YCOLS):
        cl = L(col)
        cell(op, f"{cl}{rr}", f"=IF({cl}{X['mau_link']}>0,{cl}{X[num]}/12/{cl}{X['mau_link']},0)", BLACK, VND, fill=TFILL)

# =====================================================================
# 8. DOANH THU
# =====================================================================
dt = sheet("Doanh_thu", {"A": 48, "B": 30, **{c: 13 for c in QL}, **{L(c): 15 for c in YCOLS}, L(NOTE): 55})
cell(dt, "A1", "DOANH THU THEO QUÝ (VNĐ)", TITLE)
cell(dt, "A2", "GMV = tổng tiền người dùng trả qua app. Doanh thu thuần của Synesis = hoa hồng + phí + gói thuê bao + tài trợ.", SUB)
q_header(dt, 4)
R = {}
r = 5
section(dt, r, "NGƯỜI DÙNG"); r += 1
R["mau"] = qrow(dt, r, "MAU", "người", lambda c, i: f"={mau(c)}", NUM, font=GREEN, kind="avg"); r += 1
R["cover"] = qrow(dt, r, "Hệ số phủ đối tác", "%", lambda c, i: f"=Gia_dinh!{c}${G['cover']}", PCT, font=GREEN, kind="avg"); r += 1
r += 1
section(dt, r, "1. HUẤN LUYỆN VIÊN (PT)"); r += 1
R["coach_n"] = qrow(dt, r, "Số gói HLV bán", "MAU × tỷ lệ × phủ", lambda c, i: f"=ROUND({c}{R['mau']}*{P['coach_rate']}*{c}{R['cover']},0)", NUM); r += 1
R["coach_gmv"] = qrow(dt, r, "GMV HLV", "gói × giá TB", lambda c, i: f"={c}{R['coach_n']}*{P['coach_avg']}"); r += 1
R["coach_rev"] = qrow(dt, r, "Hoa hồng HLV", "18% mới / 8% tái ký",
                      lambda c, i: f"={c}{R['coach_gmv']}*({P['coach_new_share']}*{P['coach_fee_new']}+(1-{P['coach_new_share']})*{P['coach_fee_rep']})", bold=True); r += 1
section(dt, r, "2. PHÒNG GYM / SPOT"); r += 1
R["gym_n"] = qrow(dt, r, "Số thẻ/vé gym bán", "MAU × tỷ lệ × phủ", lambda c, i: f"=ROUND({c}{R['mau']}*{P['gym_rate']}*{c}{R['cover']},0)", NUM); r += 1
R["gym_gmv"] = qrow(dt, r, "GMV gym", "thẻ × giá TB", lambda c, i: f"={c}{R['gym_n']}*{P['gym_avg']}"); r += 1
R["gym_rev"] = qrow(dt, r, "Hoa hồng gym", "20% bình quân", lambda c, i: f"={c}{R['gym_gmv']}*{P['gym_fee']}", bold=True); r += 1
section(dt, r, "3. CÂU LẠC BỘ (Club OS)"); r += 1
R["clubs"] = qrow(dt, r, "Số CLB hoạt động", "MAU / người mỗi CLB", lambda c, i: f"=ROUND({c}{R['mau']}/{P['members_club']},0)", NUM, kind="avg"); r += 1
R["club_gmv"] = qrow(dt, r, "GMV phí thành viên CLB", "CLB × thu/tháng × 3", lambda c, i: f"={c}{R['clubs']}*{P['club_collect']}*3"); r += 1
R["club_rev"] = qrow(dt, r, "Phí giao dịch CLB 3%", "", lambda c, i: f"={c}{R['club_gmv']}*{P['club_fee']}", bold=True); r += 1
R["clubos_rev"] = qrow(dt, r, "Gói Club OS Pro (đề xuất)", "CLB × % trả phí × giá × 3",
                       lambda c, i: f"=IF({i+1}>={P['clubos_start']},{c}{R['clubs']}*{P['clubos_adopt']}*{P['clubos_price']}*3,0)", bold=True); r += 1
section(dt, r, "4. VÉ SỰ KIỆN"); r += 1
R["tix_gmv"] = qrow(dt, r, "GMV vé sự kiện", "MAU × vé × giá", lambda c, i: f"={c}{R['mau']}*{P['ticket_rate']}*{P['ticket_avg']}"); r += 1
R["tix_rev"] = qrow(dt, r, "Phí vé 3%", "", lambda c, i: f"={c}{R['tix_gmv']}*{P['ticket_fee']}", bold=True); r += 1
section(dt, r, "5. TÀI TRỢ NHÃN HÀNG"); r += 1
R["sponsor"] = qrow(dt, r, "Tài trợ / quảng cáo nhãn hàng", "từ Gia_dinh", lambda c, i: f"=Gia_dinh!{c}${G['sponsor']}", font=GREEN, bold=True); r += 1
r += 1
R["gmv"] = qrow(dt, r, "TỔNG GMV QUA CỔNG THANH TOÁN", "", lambda c, i: f"={c}{R['coach_gmv']}+{c}{R['gym_gmv']}+{c}{R['club_gmv']}+{c}{R['tix_gmv']}", bold=True); r += 1
R["rev"] = qrow(dt, r, "TỔNG DOANH THU THUẦN SYNESIS", "",
                lambda c, i: f"={c}{R['coach_rev']}+{c}{R['gym_rev']}+{c}{R['club_rev']}+{c}{R['clubos_rev']}+{c}{R['tix_rev']}+{c}{R['sponsor']}", bold=True); r += 1
R["take"] = qrow(dt, r, "Take rate (doanh thu hoa hồng / GMV)", "%",
                 lambda c, i: f"=IF({c}{R['gmv']}>0,({c}{R['rev']}-{c}{R['sponsor']}-{c}{R['clubos_rev']})/{c}{R['gmv']},0)", PCT, kind="none"); r += 1
for j, col in enumerate(YCOLS):
    cl = L(col)
    cell(dt, f"{cl}{R['take']}", f"=IF({cl}{R['gmv']}>0,({cl}{R['rev']}-{cl}{R['sponsor']}-{cl}{R['clubos_rev']})/{cl}{R['gmv']},0)", BLACK, PCT, fill=TFILL)

# back-fill OPEX rows depending on revenue
qrow(op, X["p_bdcomm"], "Hoa hồng BD (5% hoa hồng HLV + gym)", "S&M",
     lambda c, i: f"=(Doanh_thu!{c}${R['coach_rev']}+Doanh_thu!{c}${R['gym_rev']})*{P['bd_comm']}")
qrow(op, X["cashback_row"], "Cashback hoá đơn gym", "thẻ gym × % nhận × 100k",
     lambda c, i: f"=Doanh_thu!{c}${R['gym_n']}*{P['cashback_claim']}*{P['cashback']}")

# =====================================================================
# 9. P/L
# =====================================================================
pl = sheet("PL", {"A": 50, "B": 22, **{c: 13 for c in QL}, **{L(c): 15 for c in YCOLS}, L(NOTE): 50})
cell(pl, "A1", "BÁO CÁO LÃI LỖ (P/L) — SYNESIS (VNĐ)", TITLE)
cell(pl, "A2", "Chuẩn P/L công ty công nghệ: Net Revenue → COGS → Gross Profit → R&D / S&M / G&A → EBITDA → D&A → EBIT → Thuế → Net Income", SUB)
q_header(pl, 4, second="Ghi chú")
L_ = {}
r = 5


def link(sh, row):
    return lambda c, i: f"={sh}!{c}${row}"


section(pl, r, "DOANH THU (Revenue)"); r += 1
L_["gmv"] = qrow(pl, r, "GMV (tham khảo, không phải doanh thu)", "memo", link("Doanh_thu", R["gmv"]), font=GREEN); r += 1
L_["r_coach"] = qrow(pl, r, "Hoa hồng huấn luyện viên", "", link("Doanh_thu", R["coach_rev"]), font=GREEN); r += 1
L_["r_gym"] = qrow(pl, r, "Hoa hồng phòng gym", "", link("Doanh_thu", R["gym_rev"]), font=GREEN); r += 1
L_["r_club"] = qrow(pl, r, "Phí giao dịch CLB + vé sự kiện", "", lambda c, i: f"=Doanh_thu!{c}${R['club_rev']}+Doanh_thu!{c}${R['tix_rev']}", font=GREEN); r += 1
L_["r_sub"] = qrow(pl, r, "Thuê bao Club OS Pro", "doanh thu định kỳ", link("Doanh_thu", R["clubos_rev"]), font=GREEN); r += 1
L_["r_spon"] = qrow(pl, r, "Tài trợ / quảng cáo nhãn hàng", "", link("Doanh_thu", R["sponsor"]), font=GREEN); r += 1
L_["rev"] = qrow(pl, r, "DOANH THU THUẦN", "", lambda c, i: f"=SUM({c}{L_['r_coach']}:{c}{L_['r_spon']})", bold=True); r += 1
r += 1
section(pl, r, "GIÁ VỐN (COGS)"); r += 1
L_["c_gw"] = qrow(pl, r, "Phí cổng thanh toán payOS", "GMV × 1% × cờ", lambda c, i: f"={c}{L_['gmv']}*{B['payos']}*{P['gw_borne']}"); r += 1
L_["c_infra"] = qrow(pl, r, "Hạ tầng cloud, SMS, bản đồ, eKYC", "", link("OPEX_Quy", X["infra"]), font=GREEN); r += 1
L_["cogs"] = qrow(pl, r, "TỔNG GIÁ VỐN", "", lambda c, i: f"={c}{L_['c_gw']}+{c}{L_['c_infra']}", bold=True); r += 1
L_["gp"] = qrow(pl, r, "LỢI NHUẬN GỘP (Gross Profit)", "", lambda c, i: f"={c}{L_['rev']}-{c}{L_['cogs']}", bold=True); r += 1
L_["gm"] = qrow(pl, r, "Biên lợi nhuận gộp", "%", lambda c, i: f"=IF({c}{L_['rev']}>0,{c}{L_['gp']}/{c}{L_['rev']},0)", PCT, kind="none"); r += 1
r += 1
section(pl, r, "CHI PHÍ HOẠT ĐỘNG (OPEX)"); r += 1
rd_people = "+".join(f"OPEX_Quy!{{c}}${x}" for x in PEOPLE["R&D"])
sm_people = "+".join(f"OPEX_Quy!{{c}}${x}" for x in PEOPLE["S&M"])
ga_people = "+".join(f"OPEX_Quy!{{c}}${x}" for x in PEOPLE["G&A"])
L_["rd"] = qrow(pl, r, "R&D — Nghiên cứu & phát triển", "nhân sự kỹ thuật + công cụ",
                lambda c, i: "=" + rd_people.format(c=c) + f"+OPEX_Quy!{c}${X['tools_rd']}", font=GREEN); r += 1
L_["sm"] = qrow(pl, r, "S&M — Bán hàng & marketing", "sale/mkt + quảng cáo + quà",
                lambda c, i: "=" + sm_people.format(c=c) + f"+OPEX_Quy!{c}${X['mkt']}", font=GREEN); r += 1
L_["ga"] = qrow(pl, r, "G&A — Quản lý & hành chính", "CEO, CSKH, pháp lý, kế toán",
                lambda c, i: "=" + ga_people.format(c=c) + f"+OPEX_Quy!{c}${X['ga']}", font=GREEN); r += 1
L_["opex"] = qrow(pl, r, "TỔNG CHI PHÍ HOẠT ĐỘNG", "", lambda c, i: f"=SUM({c}{L_['rd']}:{c}{L_['ga']})", bold=True); r += 1
L_["chk"] = qrow(pl, r, "Kiểm tra: COGS hạ tầng + OPEX − OPEX_Quy (phải = 0)", "kiểm tra",
                 lambda c, i: f"=ROUND({c}{L_['c_infra']}+{c}{L_['opex']}-OPEX_Quy!{c}${X['total']},0)", kind="flow"); r += 1
r += 1
L_["ebitda"] = qrow(pl, r, "EBITDA", "", lambda c, i: f"={c}{L_['gp']}-{c}{L_['opex']}", bold=True); r += 1
L_["ebitda_m"] = qrow(pl, r, "Biên EBITDA", "%", lambda c, i: f"=IF({c}{L_['rev']}>0,{c}{L_['ebitda']}/{c}{L_['rev']},0)", PCT, kind="none"); r += 1
capex_q = lambda i: f'SUMIFS({CB_F},{CB_D},"TS",{CB_G},{i+1})'
L_["capex"] = qrow(pl, r, "(memo) CAPEX thiết bị trong quý", "memo", lambda c, i: f"={capex_q(i)}"); r += 1
L_["da"] = qrow(pl, r, "Khấu hao thiết bị (D&A)", "12 quý, đường thẳng",
                lambda c, i: f"=SUM({QL[max(0, i-11)]}{L_['capex']}:{c}{L_['capex']})/12"); r += 1
L_["ebit"] = qrow(pl, r, "EBIT (lợi nhuận hoạt động)", "", lambda c, i: f"={c}{L_['ebitda']}-{c}{L_['da']}", bold=True); r += 1
L_["int"] = qrow(pl, r, "Chi phí lãi vay", "không vay", lambda c, i: 0, inputs=True); r += 1
L_["ebt"] = qrow(pl, r, "LỢI NHUẬN TRƯỚC THUẾ (EBT)", "", lambda c, i: f"={c}{L_['ebit']}-{c}{L_['int']}", bold=True); r += 1
L_["cum_ebt"] = qrow(pl, r, "(memo) EBT lũy kế", "chuyển lỗ", lambda c, i: f"=SUM($C${L_['ebt']}:{c}{L_['ebt']})", kind="stock"); r += 1
L_["tax"] = qrow(pl, r, "Thuế TNDN", "15% × phần lãi sau khi bù lỗ lũy kế; giảm 30% năm 2027",
                 lambda c, i: (f"=(MAX(0,{c}{L_['cum_ebt']})-MAX(0,{QL[i-1]}{L_['cum_ebt']}))*{P['cit']}" if i else f"=MAX(0,{c}{L_['cum_ebt']})*{P['cit']}")
                 + (f"*(1-{P['cit_cut_2027']})" if i < 4 else ""),
                 note="Đơn giản hoá: bù lỗ lũy kế trong toàn kỳ 5 năm (luật cho chuyển lỗ tối đa 5 năm liên tục)"); r += 1
L_["ni"] = qrow(pl, r, "LỢI NHUẬN RÒNG (Net Income)", "", lambda c, i: f"={c}{L_['ebt']}-{c}{L_['tax']}", bold=True); r += 1
L_["ni_m"] = qrow(pl, r, "Biên lợi nhuận ròng", "%", lambda c, i: f"=IF({c}{L_['rev']}>0,{c}{L_['ni']}/{c}{L_['rev']},0)", PCT, kind="none"); r += 1
for key, num in (("gm", "gp"), ("ebitda_m", "ebitda"), ("ni_m", "ni")):
    for col in YCOLS:
        cl = L(col)
        cell(pl, f"{cl}{L_[key]}", f"=IF({cl}{L_['rev']}>0,{cl}{L_[num]}/{cl}{L_['rev']},0)", BLACK, PCT, fill=TFILL)
r += 1
section(pl, r, "KPI THEO NGƯỜI DÙNG"); r += 1
L_["k_users"] = qrow(pl, r, "Người dùng lũy kế", "người", lambda c, i: f"=Gia_dinh!{c}${G['users']}", NUM, font=GREEN, kind="stock"); r += 1
L_["k_mau"] = qrow(pl, r, "MAU", "người", lambda c, i: f"=Gia_dinh!{c}${G['mau']}", NUM, font=GREEN, kind="avg"); r += 1
L_["k_arpu"] = qrow(pl, r, "Doanh thu / MAU / tháng (ARPU)", "VNĐ", lambda c, i: f"=IF({c}{L_['k_mau']}>0,{c}{L_['rev']}/3/{c}{L_['k_mau']},0)", kind="none"); r += 1
L_["k_cost"] = qrow(pl, r, "Tổng chi phí / MAU / tháng", "VNĐ", lambda c, i: f"=IF({c}{L_['k_mau']}>0,({c}{L_['cogs']}+{c}{L_['opex']})/3/{c}{L_['k_mau']},0)", kind="none"); r += 1
L_["k_cac"] = qrow(pl, r, "CAC / user mới", "VNĐ", lambda c, i: f"=OPEX_Quy!{c}${X['cac']}", font=GREEN, kind="none"); r += 1
L_["k_burn"] = qrow(pl, r, "Burn rate / tháng (nếu lỗ)", "VNĐ", lambda c, i: f"=MAX(0,-{c}{L_['ebitda']}/3)", kind="avg"); r += 1
for col in YCOLS:
    cl = L(col)
    cell(pl, f"{cl}{L_['k_arpu']}", f"=IF({cl}{L_['k_mau']}>0,{cl}{L_['rev']}/12/{cl}{L_['k_mau']},0)", BLACK, VND, fill=TFILL)
    cell(pl, f"{cl}{L_['k_cost']}", f"=IF({cl}{L_['k_mau']}>0,({cl}{L_['cogs']}+{cl}{L_['opex']})/12/{cl}{L_['k_mau']},0)", BLACK, VND, fill=TFILL)

# =====================================================================
# 10. DONG TIEN
# =====================================================================
cf = sheet("Dong_tien", {"A": 46, "B": 22, **{c: 13 for c in QL}, **{L(c): 15 for c in YCOLS}, L(NOTE): 50})
cell(cf, "A1", "DÒNG TIỀN & RUNWAY (VNĐ)", TITLE)
cell(cf, "A2", "Đơn giản hoá: thu tiền hoa hồng trong quý (chưa tính công nợ đối tác 30–60 ngày — xem báo cáo SV9).", SUB)
q_header(cf, 4, second="Ghi chú")
C = {}
r = 5
C["open"] = qrow(cf, r, "Tiền đầu kỳ", "", lambda c, i: f"={P['open_cash']}" if i == 0 else f"={QL[i-1]}{r+6}", kind="none"); r += 1
C["ni"] = qrow(cf, r, "Lợi nhuận ròng", "", lambda c, i: f"=PL!{c}${L_['ni']}", font=GREEN); r += 1
C["da"] = qrow(cf, r, "+ Khấu hao (không chi tiền)", "", lambda c, i: f"=PL!{c}${L_['da']}", font=GREEN); r += 1
C["capex"] = qrow(cf, r, "− CAPEX thiết bị", "", lambda c, i: f"=-PL!{c}${L_['capex']}", font=GREEN); r += 1
C["fund"] = qrow(cf, r, "+ Vốn góp / gọi vốn", "", lambda c, i: f"=Gia_dinh!{c}${G['funding']}", font=GREEN); r += 1
C["net"] = qrow(cf, r, "Dòng tiền thuần trong quý", "", lambda c, i: f"=SUM({c}{C['ni']}:{c}{C['fund']})", bold=True); r += 1
C["close"] = qrow(cf, r, "TIỀN CUỐI KỲ", "", lambda c, i: f"={c}{C['open']}+{c}{C['net']}", bold=True, kind="stock"); r += 1
assert C["close"] == C["open"] + 6
for j, col in enumerate(YCOLS):
    cl = L(col)
    cell(cf, f"{cl}{C['open']}", f"={YR[j][0]}{C['open']}", BLACK, VND, fill=TFILL)
r += 1
C["burn"] = qrow(cf, r, "Burn vận hành / tháng (trước vốn)", "", lambda c, i: f"=MAX(0,-({c}{C['ni']}+{c}{C['da']}+{c}{C['capex']})/3)", kind="avg"); r += 1
C["runway"] = qrow(cf, r, "Runway còn lại (tháng)", "tiền cuối kỳ / burn",
                   lambda c, i: f'=IF({c}{C["burn"]}>0,{c}{C["close"]}/{c}{C["burn"]},"Có lãi")', '0.0;(0.0);"-"', kind="none"); r += 1
r += 1
cell(cf, f"A{r}", "Tiền mặt thấp nhất trong 20 quý", BOLD)
cell(cf, f"C{r}", f"=MIN(C{C['close']}:{QL[-1]}{C['close']})", BOLD, VND, fill=SFILL)
cell(cf, f"D{r}", f'=IF(C{r}<0,"⚠ THIẾU VỐN — cần gọi thêm ít nhất số tiền này","Đủ vốn trong 5 năm")', BOLD)
C["min"] = r
r += 1
cell(cf, f"A{r}", "Tổng vốn cần huy động (5 năm)", BOLD)
cell(cf, f"C{r}", f"=SUM(C{C['fund']}:{QL[-1]}{C['fund']})+MAX(0,-C{C['min']})", BOLD, VND, fill=SFILL)
cell(cf, f"D{r}", "(vốn đã giả định + phần còn thiếu, nếu có)", SUB)

# =====================================================================
# 11. SO SANH CSDL
# =====================================================================
db = sheet("So_sanh_CSDL", {"A": 3, "B": 50, "C": 16, "D": 16, "E": 16, "F": 16, "G": 16, "H": 60})
cell(db, "B2", "SO SÁNH PHƯƠNG ÁN LƯU TRỮ DỮ LIỆU KHI USER TĂNG LỚN (chi phí / tháng, VNĐ)", TITLE)
cell(db, "B3", "Senior dev: so sánh tổng chi phí sở hữu (TCO) = tiền cloud + nhân sự vận hành, chưa tính chi phí chuyển đổi 1 lần (dòng cuối mỗi phương án).", SUB)
r = 5
header_row(db, r, {"B": "Mốc MAU", "C": "10.000", "D": "50.000", "E": "100.000", "F": "300.000", "G": "1.000.000", "H": "Ghi chú / nguồn"})
r += 1
levels = [10000, 50000, 100000, 300000, 1000000]
cols = ["C", "D", "E", "F", "G"]
cell(db, f"B{r}", "MAU", BOLD)
for c, v in zip(cols, levels):
    cell(db, f"{c}{r}", v, BLUE, NUM, fill=YELLOW)
MROW = r
r += 1
cell(db, f"B{r}", "Người dùng đăng ký (≈ MAU / 40%)")
for c in cols:
    cell(db, f"{c}{r}", f"={c}{MROW}/0.4", BLACK, NUM)
UROW = r
r += 1
cell(db, f"B{r}", "Dung lượng DB (GB)")
for c in cols:
    cell(db, f"{c}{r}", f"={c}{UROW}*{P['db_mb']}/1000", BLACK, '#,##0.0')
DBGB = r
r += 1
cell(db, f"B{r}", "Egress API (GB/tháng)")
for c in cols:
    cell(db, f"{c}{r}", f"={c}{MROW}*{P['egress_gb']}", BLACK, NUM)
EGR = r
r += 1
cell(db, f"B{r}", "Lương DevOps / tháng (có BHXH)")
for c in cols:
    cell(db, f"{c}{r}", f"={P['sal_devops']}*(1+{P['bhxh']}+{P['bonus13']})", GREEN, VND)
DEVOPS = r
r += 2


def option(title, lines, note_title):
    """lines: list of (label, [formula per col], note, fmt, is_input)."""
    global r
    for c in "BCDEFGH":
        db[f"{c}{r}"].fill = SFILL
    cell(db, f"B{r}", title, BOLD, fill=SFILL)
    cell(db, f"H{r}", note_title, SUB, fill=SFILL, align=WRAP)
    r += 1
    start = r
    rows_ = {}
    for label, vals, note, fmt, inp in lines:
        cell(db, f"B{r}", label)
        for c, v in zip(cols, vals):
            if isinstance(v, str):
                v = v.replace("PREV", str(r - 1))
            cc = cell(db, f"{c}{r}", v, BLUE if inp else BLACK, fmt or VND)
            if inp:
                cc.fill = YELLOW
        if note:
            cell(db, f"H{r}", note, SUB, align=WRAP)
        rows_[label] = r
        r += 1
    return start, r - 1, rows_


# Option A Supabase
s, e, ra = option("A. SUPABASE (đang dùng) — Postgres + Auth + Realtime + Storage trọn gói", [
    ("Gói Pro", [f"={B['supa_pro']}"] * 5, "https://supabase.com/pricing", None, False),
    ("Compute theo bậc (trừ tín dụng)", [f"=MAX(0,INDEX({TIER_VND},MATCH({c}{MROW},{TIER_TH},1))-{B['supa_credit']})" for c in cols], "Bảng bậc Bang_gia", None, False),
    ("MAU vượt 100k", [f"=MAX(0,{c}{MROW}-100000)*{B['supa_mau']}" for c in cols], "0,00325 USD/MAU", None, False),
    ("Egress vượt 250 GB", [f"=MAX(0,{c}{EGR}-250)*{B['supa_egress']}" for c in cols], "", None, False),
    ("Disk vượt 8 GB", [f"=MAX(0,{c}{DBGB}-8)*{B['supa_disk']}" for c in cols], "", None, False),
    ("Nhân sự vận hành thêm (FTE DevOps)", [0, 0, 0.25, 0.5, 0.5], "Managed: gần như không cần DevOps riêng", '0.00', True),
], "Không cần viết lại code. Hạn chế: chi phí MAU tăng tuyến tính khi > 100k; dữ liệu đặt ở Singapore.")
A_rows = (s, e)
# Option B AWS RDS
s, e, rb = option("B. AWS RDS POSTGRESQL (Singapore) + Cognito Auth + S3/CloudFront", [
    ("Instance RDS Multi-AZ (USD/tháng)", [148, 148, 300, 600, 1200],
     "t4g.medium Multi-AZ 0,203 USD/h ≈ 148 USD (sparecores.com). Mốc 100k+: ước tính cho db.r6g.large → 2xlarge, cần AWS Pricing Calculator", USD, True),
    ("Quy đổi VNĐ", [f"={c}PREV*{P['fx_usd']}" for c in cols], "", None, False),
    ("Lưu trữ gp3 + backup (0,25 USD/GB ước tính)", [f"={c}{DBGB}*2*0.25*{P['fx_usd']}" for c in cols], "Ước tính: dung lượng × 2 (backup) — cần calculator", None, False),
    ("Amazon Cognito (vượt 10k MAU × 0,015 USD)", [f"=MAX(0,{c}{MROW}-10000)*0.015*{P['fx_usd']}" for c in cols],
     "https://aws.amazon.com/cognito/pricing/ — gói Essentials, cần đối chiếu", None, False),
    ("CloudFront egress (vượt 1 TB × 0,12 USD/GB)", [f"=MAX(0,{c}{EGR}-1000)*0.12*{P['fx_usd']}" for c in cols], "Giá châu Á theo blazingcdn.com/egresscost.com", None, False),
    ("Nhân sự vận hành thêm (FTE DevOps)", [0.5, 0.5, 1, 1, 1.5], "Tự quản lý backup, nâng cấp, realtime, bảo mật", '0.00', True),
], "Phải viết lại: Auth (Supabase Auth → Cognito), Realtime chat, Storage. Giữ được Postgres + RLS.")
B_rows = (s, e)
# Option C MongoDB Atlas
s, e, rc = option("C. MONGODB ATLAS (Dedicated, AWS Singapore) + Cognito Auth", [
    ("Cluster Atlas (USD/tháng)", [57, 57, 388, 750, 1500],
     "M10 0,08 USD/h ≈ 57 USD; M30 0,54 USD/h ≈ 388 USD (mongodb.com/pricing, docs). M40/M50: ước tính, cần Atlas calculator", USD, True),
    ("Quy đổi VNĐ", [f"={c}PREV*{P['fx_usd']}" for c in cols], "", None, False),
    ("Amazon Cognito (vượt 10k MAU × 0,015 USD)", [f"=MAX(0,{c}{MROW}-10000)*0.015*{P['fx_usd']}" for c in cols], "Atlas không có Auth đầy đủ cho app", None, False),
    ("CloudFront egress", [f"=MAX(0,{c}{EGR}-1000)*0.12*{P['fx_usd']}" for c in cols], "", None, False),
    ("Nhân sự vận hành thêm (FTE DevOps)", [0.5, 0.5, 0.75, 1, 1.5], "Atlas là managed nhưng app logic (giao dịch, phân quyền) phải tự viết", '0.00', True),
], "Phải viết lại gần toàn bộ tầng dữ liệu: bỏ RLS Postgres, ledger UT, giao dịch thanh toán nhiều bảng.")
C_rows = (s, e)
# Option D self host VN cloud
s, e, rd = option("D. TỰ VẬN HÀNH POSTGRESQL TRÊN CLOUD VIỆT NAM (Viettel IDC / FPT Cloud / VNPT)", [
    ("Máy chủ DB + bản sao (VNĐ/tháng)", [4e6, 6e6, 10e6, 20e6, 45e6], "Ước tính – cần báo giá Viettel IDC, FPT Cloud, VNPT Cloud", None, True),
    ("Auth tự host (Keycloak/Supabase self-host)", [1.5e6, 2e6, 3e6, 5e6, 10e6], "Ước tính máy chủ chạy Auth", None, True),
    ("Băng thông / CDN trong nước", [f"={c}{EGR}*1500" for c in cols], "Ước tính 1.500đ/GB — cần báo giá", None, False),
    ("Nhân sự vận hành thêm (FTE DevOps)", [1, 1, 1.5, 2, 3], "Tự chịu toàn bộ vận hành 24/7", '0.00', True),
], "Ưu điểm: dữ liệu nằm tại VN → không cần hồ sơ chuyển dữ liệu ra nước ngoài, phù hợp khi có đối tác ngân hàng/doanh nghiệp lớn.")
D_rows = (s, e)

# Totals
r += 1
for c in "BCDEFGH":
    db[f"{c}{r}"].fill = HFILL
cell(db, f"B{r}", "TỔNG CHI PHÍ SỞ HỮU / THÁNG (VNĐ)", HEAD, fill=HFILL)
r += 1
TOT = {}


def total_row(label, cloud_rows, fte_row):
    global r
    cell(db, f"B{r}", label, BOLD)
    for c in cols:
        parts = "+".join(f"{c}{x}" for x in cloud_rows)
        cell(db, f"{c}{r}", f"={parts}+{c}{fte_row}*{c}{DEVOPS}", BOLD, VND)
    TOT[label] = r
    r += 1


total_row("A. Supabase", [ra["Gói Pro"], ra["Compute theo bậc (trừ tín dụng)"], ra["MAU vượt 100k"], ra["Egress vượt 250 GB"], ra["Disk vượt 8 GB"]], ra["Nhân sự vận hành thêm (FTE DevOps)"])
total_row("B. AWS RDS PostgreSQL", [rb["Quy đổi VNĐ"], rb["Lưu trữ gp3 + backup (0,25 USD/GB ước tính)"], rb["Amazon Cognito (vượt 10k MAU × 0,015 USD)"], rb["CloudFront egress (vượt 1 TB × 0,12 USD/GB)"]], rb["Nhân sự vận hành thêm (FTE DevOps)"])
total_row("C. MongoDB Atlas", [rc["Quy đổi VNĐ"], rc["Amazon Cognito (vượt 10k MAU × 0,015 USD)"], rc["CloudFront egress"]], rc["Nhân sự vận hành thêm (FTE DevOps)"])
total_row("D. Tự vận hành tại VN", [rd["Máy chủ DB + bản sao (VNĐ/tháng)"], rd["Auth tự host (Keycloak/Supabase self-host)"], rd["Băng thông / CDN trong nước"]], rd["Nhân sự vận hành thêm (FTE DevOps)"])
r += 1
cell(db, f"B{r}", "Chi phí / MAU / tháng (VNĐ)", BOLD)
r += 1
for label, row in list(TOT.items()):
    cell(db, f"B{r}", label)
    for c in cols:
        cell(db, f"{c}{r}", f"={c}{row}/{c}{MROW}", BLACK, '#,##0.0')
    r += 1
cell(db, f"B{r}", "Phương án rẻ nhất", BOLD)
first_tot, last_tot = TOT["A. Supabase"], TOT["D. Tự vận hành tại VN"]
for c in cols:
    cell(db, f"{c}{r}", f"=INDEX($B${first_tot}:$B${last_tot},MATCH(MIN({c}{first_tot}:{c}{last_tot}),{c}{first_tot}:{c}{last_tot},0))", BOLD, fill=SFILL)
r += 2
cell(db, f"B{r}", "CHI PHÍ CHUYỂN ĐỔI 1 LẦN (người-tháng dev × lương)", BOLD)
r += 1
mig = [("A. Supabase", 0, "Không chuyển đổi"),
       ("B. AWS RDS PostgreSQL", 4, "Giữ schema Postgres; viết lại Auth, Realtime, Storage"),
       ("C. MongoDB Atlas", 10, "Viết lại toàn bộ tầng dữ liệu + Auth + phân quyền + kiểm thử lại thanh toán"),
       ("D. Tự vận hành tại VN", 5, "Dựng hạ tầng, giám sát, backup, failover")]
for label, mm, note in mig:
    cell(db, f"B{r}", label)
    cell(db, f"C{r}", mm, BLUE, '0.0" người-tháng"', fill=YELLOW)
    cell(db, f"D{r}", f"=C{r}*{P['sal_backend']}*(1+{P['bhxh']}+{P['bonus13']})", BLACK, VND)
    cell(db, f"H{r}", note, SUB, align=WRAP)
    r += 1
r += 1
cell(db, f"B{r}", "KHUYẾN NGHỊ CỦA SENIOR DEV", BOLD)
r += 1
recs = [
    "1. Dữ liệu Synesis là dữ liệu QUAN HỆ (kèo ↔ thành viên ↔ chat ↔ ledger UT ↔ thanh toán). Cần giao dịch ACID nhiều bảng → PostgreSQL phù hợp hơn MongoDB.",
    "2. Đến ~100k MAU: giữ Supabase (rẻ, không tốn DevOps, code đã viết sẵn).",
    "3. 100k–300k MAU: so sánh lại bảng trên với số thật; nếu dòng Supabase MAU overage tăng mạnh → chuyển Auth hoặc lên gói Team/Enterprise đàm phán giá.",
    "4. Tiến tới ~1 triệu MAU, hoặc khi đối tác yêu cầu dữ liệu đặt tại VN: bảng trên cho thấy PostgreSQL tự vận hành trên cloud VN rẻ nhất → chuyển, giữ nguyên schema Postgres. AWS Cognito khá đắt ở quy mô lớn, nên tự host Auth.",
    "5. MongoDB chỉ nên dùng cho phần phụ như log hoạt động, feed, analytics — KHÔNG thay thế DB chính.",
]
for t in recs:
    cell(db, f"B{r}", t, BLACK, align=WRAP)
    db.merge_cells(f"B{r}:H{r}")
    db.row_dimensions[r].height = 30
    r += 1

# =====================================================================
# 12. THAO LUAN BD - DEV
# =====================================================================
tl = sheet("Thao_luan_BD_Dev", {"A": 3, "B": 16, "C": 120})
cell(tl, "B2", "BIÊN BẢN TRAO ĐỔI: BUSINESS DEVELOPMENT ↔ SENIOR DEVELOPER", TITLE)
dialog = [
    ("BD", "Mục tiêu là lên App Store và CH Play trong Q1-2027. Có phải viết lại app native không?"),
    ("Senior Dev", "Không cần viết lại. Code hiện là Next.js PWA. Mình đóng gói bằng Capacitor (nhanh) hoặc chuyển dần sang Expo/React Native. Chi phí thật nằm ở 1 mobile dev + Expo EAS 19 USD/tháng + Apple 99 USD/năm + Google 25 USD một lần. Phải có Mac để build iOS → đưa 2 laptop vào CAPEX."),
    ("BD", "Apple có lấy 15–30% doanh thu không?"),
    ("Senior Dev", "Không, với dịch vụ thực tế (buổi PT, thẻ gym, phí CLB) thanh toán ngoài app qua payOS là hợp lệ. Chỉ khi bán nội dung số trong app (gói Club OS Pro mở khoá tính năng) mới phải xem quy định In-App Purchase. Tạm thời Club OS Pro bán cho chủ nhiệm CLB qua web."),
    ("BD", "Chi phí hạ tầng tăng thế nào khi user tăng?"),
    ("Senior Dev", "Tính theo MAU: Supabase bậc compute, Mapbox miễn phí 25k MAU mobile, Places miễn phí 10k lượt, SMS chỉ tính khi đăng ký/đăng nhập lại. Xem dòng 'Chi phí hạ tầng / MAU' trong OPEX_Quy — mục tiêu giữ dưới 1.000đ/MAU/tháng."),
    ("BD", "Bản đồ hiện đang dùng Google miễn phí?"),
    ("Senior Dev", "Code đang lấy tile trực tiếp từ mt1.google.com — không được phép khi chạy thương mại. Mình chuyển sang Mapbox SDK; đã đưa vào OPEX."),
    ("BD", "Dữ liệu người dùng đặt ở đâu, có rủi ro pháp lý không?"),
    ("Senior Dev", "Supabase đặt ở Singapore → phải làm hồ sơ chuyển dữ liệu ra nước ngoài theo Luật BVDLCN. Đã thêm thuê công ty luật làm DPIA + hồ sơ chuyển dữ liệu (Outsource). Khi lớn, phương án D (cloud VN) giải quyết triệt để."),
    ("BD", "Có nên đổi sang MongoDB cho rẻ khi có nhiều user?"),
    ("Senior Dev", "Không nên làm DB chính. Dữ liệu kèo, điểm uy tín, thanh toán là quan hệ và cần giao dịch. Chuyển sang Mongo tốn ~10 người-tháng viết lại. Xem sheet So_sanh_CSDL: Postgres tự quản lý mới là bước tiếp theo hợp lý sau Supabase."),
    ("BD", "Doanh thu chính đến từ đâu?"),
    ("Senior Dev", "Theo code payos-client.ts: hoa hồng HLV 18%/8% và gym 30/20/15%. Phí CLB 3% gần như chỉ đủ trả phí cổng. Mình đề xuất thêm gói Club OS Pro để có doanh thu định kỳ, và việc của BD là ký đối tác — dòng 'Hệ số phủ đối tác' quyết định doanh thu."),
    ("BD", "Rủi ro lớn nhất về chi phí?"),
    ("Senior Dev", "Quà hiện vật đổi EXP (ngưỡng hiện tại quá thấp), cashback 100k, và lương khi tuyển dev toàn thời gian. Thứ hai là code thanh toán chưa thu được hoa hồng về tài khoản Synesis — phải sửa và pentest trước khi nhận tiền thật."),
]
r = 4
for who, text in dialog:
    cell(tl, f"B{r}", who, BOLD if who == "BD" else Font(name=FONT, bold=True, color="1F4E78", size=10))
    cell(tl, f"C{r}", text, BLACK, align=WRAP)
    tl.row_dimensions[r].height = 15 if len(text) < 110 else 30 if len(text) < 230 else 45
    r += 1

# analysis sheets + order
import os
exec(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "analysis_sheets.py")).read())  # cần analysis_sheets.py cùng thư mục
wb._sheets = [wb[n] for n in order]
for wsx in wb.worksheets:
    wsx.sheet_properties.tabColor = "70AD47" if wsx.title in ("Hoa_von", "ROI_ROE", "Do_nhay", "Phan_bien", "Data_story") else {"PL": "1F4E78", "Dong_tien": "1F4E78", "Tham_so": "FFC000", "Gia_dinh": "FFC000", "Bang_gia": "FFC000"}.get(wsx.title, "A6A6A6")
wb.save(OUT)
print("saved", OUT)
