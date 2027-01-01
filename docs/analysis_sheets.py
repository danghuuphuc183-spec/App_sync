# Executed inside build_model.py namespace (exec) — adds analysis sheets.
import json
from openpyxl.chart import BarChart, LineChart, PieChart, Reference
from openpyxl.chart.label import DataLabelList

YL = [L(c) for c in YCOLS]          # W..AA
LASTQ = QL[-1]
META = {"P": P, "G": G, "L": L_, "C": C, "X": X, "R": R}

# =====================================================================
# HOA VON (break-even & payback)
# =====================================================================
hv = sheet("Hoa_von", {"A": 52, "B": 30, **{c: 13 for c in QL}, **{c: 15 for c in YL}, L(NOTE): 55})
cell(hv, "A1", "ĐIỂM HOÀ VỐN, THỜI GIAN HOÀN VỐN & UNIT ECONOMICS", TITLE)
cell(hv, "A2", "Tách chi phí: biến đổi (theo giao dịch/user) · thu hút user (CAC) · cố định (đội ngũ, công cụ, G&A). Hoà vốn EBITDA khi lợi nhuận góp ≥ cố định + thu hút.", SUB)
q_header(hv, 4)
H = {}
r = 5
section(hv, r, "1. CẤU TRÚC LỢI NHUẬN GÓP"); r += 1
H["rev"] = qrow(hv, r, "Doanh thu thuần", "PL", lambda c, i: f"=PL!{c}${L_['rev']}", font=GREEN); r += 1
H["var"] = qrow(hv, r, "Chi phí biến đổi", "giá vốn + quà + cashback + hoa hồng BD",
                lambda c, i: f"=PL!{c}${L_['cogs']}+OPEX_Quy!{c}${X['rewards']}+OPEX_Quy!{c}${X['cashback_row']}+OPEX_Quy!{c}${X['p_bdcomm']}", font=GREEN); r += 1
H["contrib"] = qrow(hv, r, "Lợi nhuận góp (Contribution)", "", lambda c, i: f"={c}{H['rev']}-{c}{H['var']}", bold=True); r += 1
H["cm"] = qrow(hv, r, "Biên lợi nhuận góp", "%", lambda c, i: f"=IF({c}{H['rev']}>0,{c}{H['contrib']}/{c}{H['rev']},0)", PCT, kind="none"); r += 1
H["acq"] = qrow(hv, r, "Chi phí thu hút user (quảng cáo, sự kiện, content, agency)", "OPEX_Quy",
                lambda c, i: f"=OPEX_Quy!{c}${X['ads']}+OPEX_Quy!{c}${X['events']}+OPEX_Quy!{c}${X['content']}+OPEX_Quy!{c}${X['agency_mkt']}", font=GREEN); r += 1
H["fixed"] = qrow(hv, r, "Chi phí cố định (đội ngũ, công cụ, G&A)", "tổng chi phí − biến đổi − thu hút",
                  lambda c, i: f"=PL!{c}${L_['cogs']}+PL!{c}${L_['opex']}-{c}{H['var']}-{c}{H['acq']}"); r += 1
H["ebitda"] = qrow(hv, r, "EBITDA (đối chiếu với PL)", "", lambda c, i: f"={c}{H['contrib']}-{c}{H['acq']}-{c}{H['fixed']}", bold=True); r += 1
H["chk"] = qrow(hv, r, "Kiểm tra: EBITDA − PL!EBITDA (phải = 0)", "kiểm tra", lambda c, i: f"=ROUND({c}{H['ebitda']}-PL!{c}${L_['ebitda']},0)"); r += 1
H["people_share"] = qrow(hv, r, "Tỷ trọng nhân sự / tổng chi phí", "%",
                         lambda c, i: f"=IF((PL!{c}${L_['cogs']}+PL!{c}${L_['opex']})>0,OPEX_Quy!{c}${X['people']}/(PL!{c}${L_['cogs']}+PL!{c}${L_['opex']}),0)", PCT, kind="none"); r += 1
for key, num, den in (("cm", "contrib", "rev"),):
    for cl in YL:
        cell(hv, f"{cl}{H[key]}", f"=IF({cl}{H[den]}>0,{cl}{H[num]}/{cl}{H[den]},0)", BLACK, PCT, fill=TFILL)
for cl in YL:
    cell(hv, f"{cl}{H['people_share']}", f"=IF((PL!{cl}${L_['cogs']}+PL!{cl}${L_['opex']})>0,OPEX_Quy!{cl}${X['people']}/(PL!{cl}${L_['cogs']}+PL!{cl}${L_['opex']}),0)", BLACK, PCT, fill=TFILL)
r += 1
section(hv, r, "2. MAU CẦN ĐỂ HOÀ VỐN EBITDA"); r += 1
H["mau"] = qrow(hv, r, "MAU thực tế", "người", lambda c, i: f"=Gia_dinh!{c}${G['mau']}", NUM, font=GREEN, kind="avg"); r += 1
H["cpm"] = qrow(hv, r, "Lợi nhuận góp / MAU / tháng", "VNĐ", lambda c, i: f"=IF({c}{H['mau']}>0,{c}{H['contrib']}/3/{c}{H['mau']},0)", kind="none"); r += 1
H["be_mau"] = qrow(hv, r, "MAU hoà vốn (với cấu trúc chi phí của quý)", "người",
                   lambda c, i: f"=IF({c}{H['cpm']}>0,({c}{H['fixed']}+{c}{H['acq']})/3/{c}{H['cpm']},0)", NUM, kind="none",
                   note="Giả định chi phí cố định giữ nguyên khi MAU tăng — thực tế đội ngũ cũng tăng, nên đây là mức tối thiểu"); r += 1
H["gap"] = qrow(hv, r, "MAU hoà vốn / MAU thực tế", "bội số", lambda c, i: f"=IF({c}{H['mau']}>0,{c}{H['be_mau']}/{c}{H['mau']},0)", '0.0"x"', kind="none"); r += 1
H["flag"] = qrow(hv, r, "Cờ EBITDA dương", "1/0", lambda c, i: f"=IF({c}{H['ebitda']}>0,1,0)", NUM, kind="none"); r += 1
r += 1
section(hv, r, "3. DÒNG TIỀN TỰ DO & HOÀN VỐN"); r += 1
H["fcf"] = qrow(hv, r, "Dòng tiền tự do (LN ròng + khấu hao − CAPEX)", "VNĐ",
                lambda c, i: f"=Dong_tien!{c}${C['ni']}+Dong_tien!{c}${C['da']}+Dong_tien!{c}${C['capex']}", font=GREEN); r += 1
H["cumfcf"] = qrow(hv, r, "Dòng tiền tự do lũy kế (= vốn đã đốt nếu âm)", "VNĐ", lambda c, i: f"=SUM($C${H['fcf']}:{c}{H['fcf']})", kind="stock", bold=True); r += 1
H["flag2"] = qrow(hv, r, "Cờ đã thu hồi đủ vốn", "1/0", lambda c, i: f"=IF({c}{H['cumfcf']}>=0,1,0)", NUM, kind="none"); r += 1
r += 1
section(hv, r, "4. KẾT LUẬN (tự tính)", last_col=8); r += 1
hdr = 4
H["be_q"] = r
cell(hv, f"A{r}", "Quý đầu tiên EBITDA dương", BOLD)
cell(hv, f"C{r}", f'=IFERROR(INDEX($C${hdr}:${LASTQ}${hdr},MATCH(1,$C${H["flag"]}:${LASTQ}${H["flag"]},0)),"Chưa trong 5 năm")', BOLD, fill=SFILL); r += 1
H["slope"] = r
cell(hv, f"A{r}", "Tốc độ cải thiện EBITDA 4 quý cuối (VNĐ/quý)")
cell(hv, f"C{r}", f"=({LASTQ}{H['ebitda']}-{QL[-4]}{H['ebitda']})/3", BLACK, VND); r += 1
H["be_extra"] = r
cell(hv, f"A{r}", "Ngoại suy: số quý nữa để EBITDA = 0 (sau Q4-2031)")
cell(hv, f"C{r}", f'=IF({LASTQ}{H["ebitda"]}>=0,0,IF(C{H["slope"]}>0,ROUNDUP(-{LASTQ}{H["ebitda"]}/C{H["slope"]},0),"Không hội tụ"))', BLACK, '0" quý"'); r += 1
H["be_est"] = r
cell(hv, f"A{r}", "→ Ước tính quý hoà vốn EBITDA", BOLD)
cell(hv, f"C{r}", f'=IF(ISNUMBER(C{H["be_extra"]}),IF(C{H["be_extra"]}=0,C{H["be_q"]},"Q"&(MOD(20+C{H["be_extra"]}-1,4)+1)&"-"&(2027+INT((20+C{H["be_extra"]}-1)/4))),C{H["be_extra"]})', BOLD, fill=SFILL)
cell(hv, f"D{r}", "Ngoại suy tuyến tính theo xu hướng 4 quý cuối — chỉ mang tính định hướng", SUB); r += 1
H["burnt"] = r
cell(hv, f"A{r}", "Vốn đã đốt lũy kế đến khi hết kỳ (VNĐ)", BOLD)
cell(hv, f"C{r}", f"=MAX(0,-{LASTQ}{H['cumfcf']})", BOLD, VND); r += 1
H["margin_after"] = r
cell(hv, f"A{r}", "Giả định biên lãi ròng sau khi hoà vốn")
cell(hv, f"C{r}", 0.15, BLUE, PCT, fill=YELLOW)
cell(hv, f"D{r}", "Giả định để ngoại suy thời gian hoàn vốn — sửa được", SUB); r += 1
H["payback_years"] = r
cell(hv, f"A{r}", "Ngoại suy: số năm lãi để thu hồi vốn đã đốt", BOLD)
cell(hv, f"C{r}", f"=IF({YL[-1]}{H['rev']}*C{H['margin_after']}>0,C{H['burnt']}/({YL[-1]}{H['rev']}*C{H['margin_after']}),0)", BOLD, '0.0" năm"')
cell(hv, f"D{r}", "Cách tính: vốn đã đốt / (doanh thu năm 5 × biên lãi) — giả định doanh thu không tăng thêm (thận trọng)", SUB); r += 1
H["payback_q"] = r
cell(hv, f"A{r}", "Quý thu hồi đủ vốn trong kỳ 5 năm", BOLD)
cell(hv, f"C{r}", f'=IFERROR(INDEX($C${hdr}:${LASTQ}${hdr},MATCH(1,$C${H["flag2"]}:${LASTQ}${H["flag2"]},0)),"Chưa trong 5 năm")', BOLD, fill=SFILL); r += 1
r += 1
section(hv, r, "5. LTV / CAC", last_col=8); r += 1
H["life"] = r
cell(hv, f"A{r}", "Vòng đời trung bình 1 user hoạt động (tháng)")
cell(hv, f"C{r}", 12, BLUE, NUM, fill=YELLOW)
cell(hv, f"D{r}", "Giả định — cần đo cohort retention thật sau khi launch", SUB); r += 1
H["ltv_row"] = r
cell(hv, f"A{r}", "LTV năm 5 = lợi nhuận góp/MAU/tháng × vòng đời")
cell(hv, f"C{r}", f"=IF({YL[-1]}{H['mau']}>0,{YL[-1]}{H['contrib']}/12/{YL[-1]}{H['mau']},0)*C{H['life']}", BLACK, VND); r += 1
H["cac_row"] = r
cell(hv, f"A{r}", "CAC năm 5 = chi phí thu hút / user mới")
cell(hv, f"C{r}", f"=IF(Gia_dinh!{YL[-1]}${G['new']}>0,{YL[-1]}{H['acq']}/Gia_dinh!{YL[-1]}${G['new']},0)", BLACK, VND); r += 1
H["ltvcac"] = r
cell(hv, f"A{r}", "LTV / CAC", BOLD)
cell(hv, f"C{r}", f"=IF(C{H['cac_row']}>0,C{H['ltv_row']}/C{H['cac_row']},0)", BOLD, '0.0"x"', fill=SFILL)
cell(hv, f"D{r}", "Quy tắc thường dùng trong ngành: ≥ 3x là mô hình thu hút user bền vững", SUB); r += 1
META["H"] = H

# =====================================================================
# ROI / ROE
# =====================================================================
ro = sheet("ROI_ROE", {"A": 3, "B": 56, "C": 16, "D": 16, "E": 16, "F": 16, "G": 16, "H": 18, "I": 60})
cell(ro, "B2", "ROI & ROE — TỶ SUẤT SINH LỜI TRÊN VỐN ĐẦU TƯ VÀ VỐN CHỦ SỞ HỮU", TITLE)
cell(ro, "B3", "ROI = Lợi nhuận ròng / Vốn đầu tư · ROE = Lợi nhuận ròng năm / Vốn chủ sở hữu bình quân năm. Vốn bổ sung = số tiền cần thêm để quỹ tiền không âm (đưa vào Năm 1, thận trọng).", SUB)
header_row(ro, 5, {"B": "Chỉ tiêu", "C": YEARS[0], "D": YEARS[1], "E": YEARS[2], "F": YEARS[3], "G": YEARS[4], "H": "Tổng 5 năm", "I": "Ghi chú"})
RC = ["C", "D", "E", "F", "G"]
Q = {}
r = 6


def yrow(label, fn, fmt=VND, total=None, note=None, bold=False):
    global r
    cell(ro, f"B{r}", label, BOLD if bold else BLACK)
    for j, c in enumerate(RC):
        cell(ro, f"{c}{r}", fn(c, j), BOLD if bold else BLACK, fmt)
    if total:
        cell(ro, f"H{r}", total(r), BOLD, fmt, fill=TFILL)
    if note:
        cell(ro, f"I{r}", note, SUB, align=WRAP)
    r += 1
    return r - 1


Q["rev"] = yrow("Doanh thu thuần", lambda c, j: f"=PL!{YL[j]}${L_['rev']}", total=lambda rr: f"=SUM(C{rr}:G{rr})")
Q["ni"] = yrow("Lợi nhuận ròng", lambda c, j: f"=PL!{YL[j]}${L_['ni']}", total=lambda rr: f"=SUM(C{rr}:G{rr})", bold=True)
Q["fund"] = yrow("Vốn góp theo kế hoạch (Gia_dinh)", lambda c, j: f"=Gia_dinh!{YL[j]}${G['funding']}", total=lambda rr: f"=SUM(C{rr}:G{rr})")
Q["extra"] = yrow("Vốn bổ sung cần thiết để không âm tiền", lambda c, j: f"=MAX(0,-Dong_tien!$C${C['min']})" if j == 0 else "=0",
                  total=lambda rr: f"=SUM(C{rr}:G{rr})", note="Lấy từ Dong_tien: tiền mặt thấp nhất 20 quý")
Q["cap"] = yrow("Vốn đầu tư lũy kế", lambda c, j: (f"=C{Q['fund']}+C{Q['extra']}" if j == 0 else f"={RC[j-1]}{r}+{c}{Q['fund']}+{c}{Q['extra']}"), bold=True)
Q["eq_open"] = yrow("Vốn chủ sở hữu đầu năm", lambda c, j: "=0" if j == 0 else f"={RC[j-1]}{r+1}")
Q["eq_close"] = yrow("Vốn chủ sở hữu cuối năm (vốn góp + lãi/lỗ lũy kế)", lambda c, j: f"={c}{Q['cap']}+SUM($C{Q['ni']}:{c}{Q['ni']})", bold=True)
assert Q["eq_close"] == Q["eq_open"] + 1
Q["eq_avg"] = yrow("Vốn chủ sở hữu bình quân", lambda c, j: f"=({c}{Q['eq_open']}+{c}{Q['eq_close']})/2" if j else f"=({c}{Q['cap']}+{c}{Q['eq_close']})/2",
                   note="Năm 1: bình quân giữa vốn góp và vốn cuối năm")
r += 1
Q["roe"] = yrow("ROE năm", lambda c, j: f'=IF({c}{Q["eq_close"]}>0.01*{c}{Q["cap"]},{c}{Q["ni"]}/{c}{Q["eq_avg"]},"n/a (vốn chủ ≈ 0)")', PCT, bold=True,
                note="Âm khi còn lỗ. Khi lỗ lũy kế ăn hết vốn góp (vốn chủ ≈ 0), ROE không còn ý nghĩa nên ghi n/a")
Q["roi_y"] = yrow("ROI năm (LN ròng năm / vốn đầu tư lũy kế)", lambda c, j: f"=IF({c}{Q['cap']}>0,{c}{Q['ni']}/{c}{Q['cap']},0)", PCT)
Q["roi_cum"] = yrow("ROI lũy kế (LN ròng lũy kế / vốn đầu tư lũy kế)", lambda c, j: f"=IF({c}{Q['cap']}>0,SUM($C{Q['ni']}:{c}{Q['ni']})/{c}{Q['cap']},0)", PCT, bold=True)
r += 1
cell(ro, f"B{r}", "ROI 5 NĂM (kế toán)", BOLD)
cell(ro, f"C{r}", f"=IF(G{Q['cap']}>0,H{Q['ni']}/G{Q['cap']},0)", BOLD, PCT, fill=SFILL)
Q["roi5"] = r
cell(ro, f"I{r}", "Cách tính: tổng lãi ròng 5 năm / tổng vốn đầu tư. −100% nghĩa là mất toàn bộ vốn nếu dừng ở năm 5 và không bán được công ty", SUB, align=WRAP); r += 2
section(ro, r, "ROI NHÀ ĐẦU TƯ THEO ĐỊNH GIÁ (startup thường sinh lời qua giá trị công ty, không qua lãi kế toán)", last_col=9); r += 1
cell(ro, f"B{r}", "Bội số định giá / doanh thu năm 5 (EV/Revenue)")
cell(ro, f"C{r}", 3, BLUE, '0.0"x"', fill=YELLOW)
cell(ro, f"I{r}", "GIẢ ĐỊNH — cần dẫn chứng thương vụ marketplace thể thao/fitness tương tự trước khi dùng với nhà đầu tư", SUB, align=WRAP)
Q["mult"] = r; r += 1
cell(ro, f"B{r}", "Giá trị doanh nghiệp ước tính cuối năm 5")
cell(ro, f"C{r}", f"=G{Q['rev']}*C{Q['mult']}", BLACK, VND); Q["ev"] = r; r += 1
cell(ro, f"B{r}", "ROI nhà đầu tư nếu bán ở năm 5 = (giá trị − vốn) / vốn", BOLD)
cell(ro, f"C{r}", f"=IF(G{Q['cap']}>0,(C{Q['ev']}-G{Q['cap']})/G{Q['cap']},0)", BOLD, PCT, fill=SFILL); Q["roi_exit"] = r; r += 1
cell(ro, f"B{r}", "Bội số định giá cần để hoà vốn cho nhà đầu tư")
cell(ro, f"C{r}", f"=IF(G{Q['rev']}>0,G{Q['cap']}/G{Q['rev']},0)", BLACK, '0.0"x"'); Q["mult_be"] = r; r += 1
META["Q"] = Q

# =====================================================================
# DO NHAY (filled by scenario runner)
# =====================================================================
dn = sheet("Do_nhay", {"A": 3, "B": 30, "C": 60, "D": 15, "E": 15, "F": 15, "G": 16, "H": 16, "I": 16, "J": 12, "K": 12, "L": 18})
cell(dn, "B2", "PHÂN TÍCH ĐỘ NHẠY — CHẠY LẠI TOÀN BỘ MÔ HÌNH THEO TỪNG KỊCH BẢN", TITLE)
cell(dn, "B3", "Giá trị tĩnh (không tự cập nhật): mỗi dòng là kết quả chạy mô hình với các thay đổi ở cột C. Chạy lại bằng docs/build_pl_model.py nếu đổi giả định.", SUB)
header_row(dn, 5, {"B": "Kịch bản", "C": "Thay đổi so với cơ sở", "D": "DT năm 5 (tr)", "E": "Chi phí năm 5 (tr)", "F": "EBITDA năm 5 (tr)",
                   "G": "LN ròng lũy kế 5 năm (tr)", "H": "Vốn cần huy động (tr)", "I": "Quý EBITDA dương", "J": "ROI 5 năm", "K": "ROE năm 5", "L": "Ước tính hoà vốn EBITDA"})
dn.freeze_panes = "C6"
import os as _os
_sj = _os.path.join(_os.path.dirname(OUT) or ".", "scenarios.json")
SCN = json.load(open(_sj)) if _os.path.exists(_sj) else []
r = 6
for s in SCN:
    cell(dn, f"B{r}", s["name"], BOLD)
    cell(dn, f"C{r}", s["desc"], BLACK, align=WRAP)
    for col, k in zip("DEFGH", ("rev5", "cost5", "ebitda5", "ni_cum", "cap")):
        cell(dn, f"{col}{r}", round(s[k] / 1e6), BLACK, NUM)
    cell(dn, f"I{r}", s["be_q"], BOLD)
    cell(dn, f"J{r}", s["roi5"], BLACK, PCT)
    cell(dn, f"K{r}", s["roe5"], BLACK, PCT if isinstance(s["roe5"], (int, float)) else None)
    cell(dn, f"L{r}", s["be_est"], BLACK)
    dn.row_dimensions[r].height = 42
    r += 1
if SCN:
    r += 1
    section(dn, r, "EBITDA THEO QUÝ CỦA CÁC KỊCH BẢN CHÍNH (triệu VNĐ)", last_col=12); r += 1
    t0 = r
    cell(dn, f"B{r}", "Quý", BOLD)
    for i, qn in enumerate(QUARTERS):
        cell(dn, f"{L(3+i)}{r}", qn, BOLD)
    r += 1
    keep = [s for s in SCN if s["name"][:2] in ("S0", "S1", "S3", "S4", "S5")]
    for s in keep:
        cell(dn, f"B{r}", s["name"])
        for i, v in enumerate(s["ebitda_q"]):
            cell(dn, f"{L(3+i)}{r}", round(v / 1e6), BLACK, NUM)
        r += 1
    lc = LineChart(); lc.title = "EBITDA theo quý — so sánh kịch bản (triệu VNĐ)"
    lc.add_data(Reference(dn, min_col=2, max_col=22, min_row=t0 + 1, max_row=r - 1), from_rows=True, titles_from_data=True)
    lc.set_categories(Reference(dn, min_col=3, max_col=22, min_row=t0))
    lc.roundedCorners = False; lc.legend.position = "b"; lc.width, lc.height = 26, 10
    lc.x_axis.tickLblPos = "low"; lc.x_axis.delete = False; lc.y_axis.delete = False
    for s_ in lc.series:
        s_.smooth = False
    dn.add_chart(lc, f"B{r + 1}")

# =====================================================================
# PHAN BIEN (Q&A critique, live numbers)
# =====================================================================
pb = sheet("Phan_bien", {"A": 3, "B": 22, "C": 62, "D": 30, "E": 52, "F": 62, "G": 14})
cell(pb, "B2", "PHẢN BIỆN 4 CÂU HỎI CHÍNH (số liệu trong cột C tự cập nhật theo mô hình)", TITLE)
header_row(pb, 4, {"B": "Câu hỏi", "C": "Trả lời từ mô hình", "D": "Bằng chứng (sheet)", "E": "Câu hỏi phản biện (người chấm / nhà đầu tư)", "F": "Trả lời phản biện", "G": "Độ tin cậy"})


def tr(x):  # text of millions
    return f'TEXT(({x})/1000000,"#,##0")&" tr"'


def tp(x):
    return f'TEXT({x},"0%")'


W, Y5 = YL[0], YL[-1]
_S = {s["name"].split()[0]: s for s in SCN}
def _m(x): return f"{x/1e9:,.1f} tỷ".replace(".", ",")
if _S:
    RESP2 = (f"Không đáng làm nếu giữ nguyên kế hoạch (S0: lỗ lũy kế {_m(-_S['S0']['ni_cum'])}, cần {_m(_S['S0']['cap'])} vốn). "
             f"Nhưng chỉ cần tinh gọn đội ngũ (S3) là EBITDA dương ở {_S['S3']['be_q']} và vốn cần giảm còn {_m(_S['S3']['cap'])}. "
             f"Thêm đòn bẩy doanh thu (S4) thì EBITDA dương từ {_S['S4']['be_q']}, vốn cần {_m(_S['S4']['cap'])}. "
             f"Kết luận: hoà vốn là bài toán quản trị chi phí lương và đàm phán phí, không phải bài toán số user (xem Do_nhay).")
    RESP5 = (f"Mô hình tách 3 loại số: (1) có nguồn chính thức, (2) lấy từ code app, (3) giả định hành vi (MAU, tỷ lệ mua). Loại 3 là rủi ro chính và đã chạy độ nhạy (Do_nhay): "
             f"users × 0,6 hay × 1,5 thì kịch bản cơ sở vẫn không hoà vốn trong 5 năm; nhân sự vẫn chiếm ~2/3 chi phí Năm 1. "
             f"Vì vậy kết luận 'chi phí cố định quyết định thời điểm hoà vốn' đứng vững dù dự báo user sai.")
else:
    RESP2 = RESP5 = "Chạy run_scen.py để có số liệu kịch bản"
qa = [
    ("1. Chi phí vận hành chính ban đầu",
     f'="Năm 1 tổng chi phí "&{tr(f"PL!{W}{L_["cogs"]}+PL!{W}{L_["opex"]}")}&": nhân sự "&{tp(f"OPEX_Quy!{W}{X["people"]}/OPEX_Quy!{W}{X["total"]}")}&", marketing+quà "&{tp(f"OPEX_Quy!{W}{X["mkt"]}/OPEX_Quy!{W}{X["total"]}")}&", pháp lý & G&A "&{tp(f"OPEX_Quy!{W}{X["ga"]}/OPEX_Quy!{W}{X["total"]}")}&", hạ tầng cloud chỉ "&{tp(f"OPEX_Quy!{W}{X["infra"]}/OPEX_Quy!{W}{X["total"]}")}&". Trước launch cần "&{tr("Chi_phi_ban_dau!F" + str(cb.max_row))}&"."',
     "OPEX_Quy cột Năm 1; Chi_phi_ban_dau", "Đề án SV9 chỉ ghi 195 triệu cho Năm 1. Sao mô hình lại gấp ~12 lần?",
     "Đề án tính 4 người bán thời gian 85 triệu/năm (~1,8 tr/người/tháng), thấp hơn mặt bằng tuyển dụng (React Native 15–25 tr/tháng theo TopCV/TopDev) và chưa có BHXH 21,5%. Mô hình cho phép hạ 'Hệ số lương Năm 1' (Tham_so) nếu đội sáng lập nhận cổ phần thay lương — xem kịch bản 'Tinh gọn' ở Do_nhay.", "Cao"),
    ("1b. Hạ tầng có rẻ thật không?",
     f'="Hạ tầng cloud Năm 1 = "&{tr(f"OPEX_Quy!{W}{X["infra"]}")}&", tương đương "&TEXT(OPEX_Quy!{W}{X["infra"]}/12/PL!{W}{L_["k_mau"]},"#,##0")&"đ/MAU/tháng; Năm 5 "&TEXT(OPEX_Quy!{Y5}{X["infra"]}/12/PL!{Y5}{L_["k_mau"]},"#,##0")&"đ/MAU/tháng."',
     "OPEX_Quy mục A; Bang_gia", "Supabase/Mapbox có thể tăng giá đột ngột khi nhiều user?",
     "Mọi đơn giá lấy từ trang giá chính thức có link (Bang_gia). Khi vượt ~300k MAU, sheet So_sanh_CSDL cho thấy chuyển sang PostgreSQL tự vận hành giảm chi phí/MAU. Rủi ro lớn hơn là egress ảnh/video — đã tách sang Cloudflare R2 (không tính phí egress).", "Cao"),
    ("2. Khi nào hoàn vốn?",
     f'="Quý EBITDA dương đầu tiên: "&Hoa_von!C{H["be_q"]}&". Ngoại suy xu hướng: "&Hoa_von!C{H["be_est"]}&". Vốn đã đốt đến cuối kỳ "&{tr(f"Hoa_von!C{H['burnt']}")}&"; cần thêm ~"&TEXT(Hoa_von!C{H["payback_years"]},"0.0")&" năm lãi để thu hồi."',
     "Hoa_von mục 2–4", "Nếu 5 năm chưa hoà vốn thì dự án có đáng làm không?",
     RESP2, "Trung bình"),
    ("3. Doanh thu đến từ đâu?",
     f'="Năm 5: HLV "&{tp(f"PL!{Y5}{L_["r_coach"]}/PL!{Y5}{L_["rev"]}")}&", gym "&{tp(f"PL!{Y5}{L_["r_gym"]}/PL!{Y5}{L_["rev"]}")}&", CLB+vé "&{tp(f"PL!{Y5}{L_["r_club"]}/PL!{Y5}{L_["rev"]}")}&", Club OS Pro "&{tp(f"PL!{Y5}{L_["r_sub"]}/PL!{Y5}{L_["rev"]}")}&", nhãn hàng "&{tp(f"PL!{Y5}{L_["r_spon"]}/PL!{Y5}{L_["rev"]}")}&". Take rate "&{tp(f"Doanh_thu!{Y5}{R['take']}")}&" trên GMV "&{tr(f"PL!{Y5}{L_['gmv']}")}&"."',
     "Doanh_thu; PL", "Tỷ lệ 1,5% MAU mua gói PT mỗi quý có phải quá lạc quan?",
     "Quy ra hình ảnh dễ kiểm chứng: 1 CLB 60 người ≈ 1 người mua gói PT mỗi quý; 2% mua thẻ gym ≈ 1 người/CLB/quý. Hệ số phủ đối tác chỉ đạt 100% từ Năm 3. Đây là con số cần kiểm chứng bằng pilot 3 tháng với 1–2 phòng gym trước khi gọi vốn.", "Trung bình"),
    ("3b. Phụ thuộc HLV/gym có rủi ro?",
     f'="Hoa hồng HLV + gym chiếm "&{tp(f"(PL!{Y5}{L_["r_coach"]}+PL!{Y5}{L_["r_gym"]})/PL!{Y5}{L_["rev"]}")}&" doanh thu năm 5."',
     "PL", "Đối tác 'ém khách', giao dịch ngoài app thì sao?",
     "Code đã có chính sách chống: hoa hồng tái ký HLV giảm còn 8%, cashback 100k cho người chụp hoá đơn gym (đã tính vào chi phí). Nên đa dạng hoá bằng Club OS Pro và tài trợ nhãn hàng.", "Trung bình"),
    ("4. ROI, ROE bao nhiêu?",
     f'="ROI kế toán 5 năm: "&{tp(f"ROI_ROE!C{Q['roi5']}")}&". ROE năm 5: "&IF(ISNUMBER(ROI_ROE!G{Q["roe"]}),{tp(f"ROI_ROE!G{Q['roe']}")},"n/a")&". ROI nhà đầu tư nếu định giá "&TEXT(ROI_ROE!C{Q["mult"]},"0.0")&"x doanh thu năm 5: "&{tp(f"ROI_ROE!C{Q['roi_exit']}")}&"."',
     "ROI_ROE", "ROI âm thì tại sao nhà đầu tư vẫn rót vốn?",
     f'Startup giai đoạn đầu được đánh giá bằng tăng trưởng và giá trị công ty, không bằng lãi kế toán. Dòng "Bội số định giá cần để hoà vốn" (ROI_ROE) cho biết cần định giá bao nhiêu lần doanh thu để nhà đầu tư không lỗ. Bội số 3x là giả định, phải dẫn thương vụ tương tự.', "Thấp–Trung bình"),
    ("5. Vì sao con số thực tế?",
     '="Giá phần mềm: link nguồn ở Bang_gia; tỷ lệ hoa hồng: lấy từ code payos-client.ts; lương: tin tuyển dụng TopDev/TopCV; BHXH 21,5% và thuế TNDN 15%: văn bản 2025–2026; ô vàng là giả định có thể sửa."',
     "Bang_gia; Tham_so cột E", "Nhiều giả định là 'ước tính' — sao tin được?",
     RESP5, "Cao (cấu trúc) / Trung bình (dự báo)"),
]
r = 5
for q_, ans, ev, crit, resp, conf in qa:
    cell(pb, f"B{r}", q_, BOLD, align=WRAP)
    cell(pb, f"C{r}", ans, BLACK, align=WRAP)
    cell(pb, f"D{r}", ev, SUB, align=WRAP)
    cell(pb, f"E{r}", crit, BLACK, align=WRAP)
    cell(pb, f"F{r}", resp, BLACK, align=WRAP)
    cell(pb, f"G{r}", conf, BOLD, align=WRAP)
    pb.row_dimensions[r].height = 120
    r += 1

# =====================================================================
# DATA STORY (narrative + charts)
# =====================================================================
ds = sheet("Data_story", {"A": 3, "B": 30, "C": 16, "D": 16, "E": 16, "F": 16, "G": 16, "H": 4, "I": 16})
cell(ds, "B2", "DATA STORY — SYNESIS: TỪ APP SINH VIÊN ĐẾN DOANH NGHIỆP CÓ LÃI", TITLE)
cell(ds, "B3", "5 màn kể chuyện, số tự cập nhật theo mô hình. Biểu đồ đọc dữ liệu từ bảng ngay bên dưới.", SUB)
header_row(ds, 5, {"B": "Chỉ tiêu (triệu VNĐ)", "C": YEARS[0], "D": YEARS[1], "E": YEARS[2], "F": YEARS[3], "G": YEARS[4]})
S = {}
srows = [("rev", "Doanh thu thuần", lambda j: f"=PL!{YL[j]}{L_['rev']}/1000000"),
         ("cost", "Tổng chi phí", lambda j: f"=(PL!{YL[j]}{L_['cogs']}+PL!{YL[j]}{L_['opex']})/1000000"),
         ("ebitda", "EBITDA", lambda j: f"=PL!{YL[j]}{L_['ebitda']}/1000000"),
         ("cash", "Tiền cuối năm", lambda j: f"=Dong_tien!{YL[j]}{C['close']}/1000000"),
         ("mau", "MAU bình quân (người)", lambda j: f"=PL!{YL[j]}{L_['k_mau']}"),
         ("people", "Chi phí nhân sự", lambda j: f"=OPEX_Quy!{YL[j]}{X['people']}/1000000")]
r = 6
for key, label, fn in srows:
    cell(ds, f"B{r}", label)
    for j, c in enumerate(["C", "D", "E", "F", "G"]):
        cell(ds, f"{c}{r}", fn(j), GREEN, NUM)
    S[key] = r
    r += 1
r += 1
mix0 = r
cell(ds, f"B{r}", "Cơ cấu doanh thu năm 5", BOLD); r += 1
for label, key in (("HLV", "r_coach"), ("Phòng gym", "r_gym"), ("CLB + vé", "r_club"), ("Club OS Pro", "r_sub"), ("Nhãn hàng", "r_spon")):
    cell(ds, f"B{r}", label)
    cell(ds, f"C{r}", f"=PL!{Y5}{L_[key]}/1000000", GREEN, NUM)
    r += 1
mix1 = r - 1
r += 1
story = [
    ("Màn 1 — Vấn đề", f'="Sinh viên khó duy trì tập luyện vì thiếu bạn tập cùng trình độ. Synesis ghép kèo theo giờ + loại buổi + bán kính 3 km, ràng buộc bằng Điểm Uy tín. Mục tiêu: "&TEXT(Gia_dinh!{QL[-1]}{G["users"]},"#,##0")&" người dùng sau 5 năm."'),
    ("Màn 2 — Chi phí thật", f'="Năm 1 tốn "&TEXT(C{S["cost"]},"#,##0")&" triệu, trong đó nhân sự "&TEXT(C{S["people"]},"#,##0")&" triệu. Hạ tầng cloud rất rẻ; chi phí thật là con người."'),
    ("Màn 3 — Tiền đến từ đâu", f'="Doanh thu chủ yếu từ hoa hồng HLV và phòng gym; doanh thu năm 5 đạt "&TEXT(G{S["rev"]},"#,##0")&" triệu, tăng "&TEXT(IF(C{S["rev"]}>0,G{S["rev"]}/C{S["rev"]},0),"#,##0")&" lần so với năm 1."'),
    ("Màn 4 — Khi nào có lãi", f'="EBITDA năm 5: "&TEXT(G{S["ebitda"]},"#,##0")&" triệu. Quý EBITDA dương: "&Hoa_von!C{H["be_q"]}&"; ngoại suy: "&Hoa_von!C{H["be_est"]}&"."'),
    ("Màn 5 — Đề xuất", '="Gọi vốn theo từng mốc chứng minh: (1) pilot 3 tháng với 2 phòng gym để đo tỷ lệ mua thật, (2) tinh gọn đội ngũ năm đầu, (3) bán Club OS Pro cho CLB để có doanh thu định kỳ. Xem kịch bản ở sheet Do_nhay."'),
]
for title, text in story:
    cell(ds, f"B{r}", title, BOLD)
    cell(ds, f"C{r}", text, BLACK, align=WRAP)
    ds.merge_cells(f"C{r}:G{r}")
    ds.row_dimensions[r].height = 48
    r += 1
cats = Reference(ds, min_col=3, max_col=7, min_row=5)


def fix(ch):
    ch.roundedCorners = False
    if ch.legend is not None:
        ch.legend.overlay = False
        ch.legend.position = "b"
    if ch.title is not None and hasattr(ch.title, "overlay"):
        ch.title.overlay = False
    try:
        ch.x_axis.delete = False
        ch.y_axis.delete = False
    except AttributeError:
        pass
    ch.width, ch.height = 16, 8
    try:
        ch.x_axis.tickLblPos = "low"
    except AttributeError:
        pass
    for s_ in ch.series:
        if hasattr(s_, "smooth"):
            s_.smooth = False


b1 = BarChart(); b1.type = "col"; b1.title = "Doanh thu vs Tổng chi phí (triệu VNĐ)"
b1.add_data(Reference(ds, min_col=2, max_col=7, min_row=S["rev"], max_row=S["cost"]), from_rows=True, titles_from_data=True)
b1.set_categories(cats); fix(b1); ds.add_chart(b1, "I5")
# drop column B (unit text) from series: rebuild using C..V only
l1 = LineChart(); l1.title = "EBITDA theo quý (VNĐ)"
l1.add_data(Reference(pl, min_col=3, max_col=2 + len(QL), min_row=L_["ebitda"]), from_rows=True, titles_from_data=False)
l1.set_categories(Reference(pl, min_col=3, max_col=2 + len(QL), min_row=4))
l1.legend = None; fix(l1); ds.add_chart(l1, "I22")
l2 = LineChart(); l2.title = "Tiền mặt cuối năm (triệu VNĐ)"
l2.add_data(Reference(ds, min_col=2, max_col=7, min_row=S["cash"]), from_rows=True, titles_from_data=True)
l2.set_categories(cats); fix(l2); ds.add_chart(l2, "I39")
p1 = PieChart(); p1.title = "Cơ cấu doanh thu năm 5"
p1.add_data(Reference(ds, min_col=3, min_row=mix0 + 1, max_row=mix1), titles_from_data=False)
p1.set_categories(Reference(ds, min_col=2, min_row=mix0 + 1, max_row=mix1))
p1.dataLabels = DataLabelList(); p1.dataLabels.showPercent = True
for _k in ('showVal', 'showCatName', 'showSerName', 'showLegendKey'):
    setattr(p1.dataLabels, _k, False)
p1.roundedCorners = False; p1.legend.overlay = False; p1.legend.position = "r"; p1.width, p1.height = 16, 8
ds.add_chart(p1, "B" + str(r + 2))

order = ["Huong_dan", "Data_story", "Phan_bien", "PL", "Dong_tien", "Hoa_von", "ROI_ROE", "Do_nhay", "OPEX_Quy", "Doanh_thu",
         "Chi_phi_ban_dau", "Outsource", "So_sanh_CSDL", "Gia_dinh", "Tham_so", "Bang_gia", "Thao_luan_BD_Dev"]
META["mix"] = [mix0, mix1]
META["ROLE"] = {k: v[0] for k, v in ROLE_ROWS.items()}
META["office"] = G["office"]
json.dump(META, open(OUT + ".json", "w"))
