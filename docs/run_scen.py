import json, shutil, subprocess, sys, re
from openpyxl import load_workbook
from openpyxl.utils import get_column_letter as L
RECALC = "/root/.claude/skills/synced/a6a3b99c-775b-4c42-b618-48e3d7849bca_ccf87c13-3367-4d5d-abf1-378a1d2cc16c/xlsx/scripts/recalc.py"
BASE = "m5.xlsx"; M = json.load(open(BASE + ".json"))
QL = [L(c) for c in range(3, 23)]
def pref(k):  # "Tham_so!$C$n" -> (sheet, cell)
    s, c = M["P"][k].split("!"); return s, c.replace("$", "")
LEAN_FTE = {"cs": 2, "devops": 0.5}
def lean(wb):
    ws = wb["Tham_so"]
    for k, v in (("sal_y1", 0.5), ("content_month", 2500000)):
        s, c = pref(k); wb[s][c] = v
    gd = wb["Gia_dinh"]
    for c in QL: gd[f"{c}{M['office']}"] = 0
    for role, row in M["ROLE"].items():
        v7 = gd[f"{QL[7]}{row}"].value
        for i in range(8, 20):
            v = v7
            if i >= 12 and role in LEAN_FTE: v = max(v7, LEAN_FTE[role])
            gd[f"{QL[i]}{row}"] = v
def levers(wb):
    for k, v in (("clubos_adopt", 0.25), ("clubos_price", 299000), ("coach_rate", 0.025), ("gw_borne", 0)):
        s, c = pref(k); wb[s][c] = v
def setp(k, v):
    def f(wb):
        s, c = pref(k); wb[s][c] = v
    return f
SC = [
 ("S0 Cơ sở", "Giữ nguyên mọi giả định", []),
 ("S1 Thận trọng", "Người dùng × 0,6", [setp("scenario", 1)]),
 ("S2 Tăng trưởng", "Người dùng × 1,5", [setp("scenario", 3)]),
 ("S3 Tinh gọn", "Lương năm 1 = 50% (+ESOP); không thuê coworking; content 2,5 tr/tháng; giữ đội ngũ ở mức cuối Năm 2 (chỉ thêm CSKH 2, DevOps 0,5 từ Năm 4)", [lean]),
 ("S3a S3 + chỉ Club OS Pro", "S3 + Club OS Pro 25% CLB × 299k/tháng", [lean, setp("clubos_adopt", 0.25), setp("clubos_price", 299000)]),
 ("S3b S3 + chỉ tăng tỷ lệ mua HLV", "S3 + 2,5% MAU mua gói HLV/quý (thay vì 1,5%)", [lean, setp("coach_rate", 0.025)]),
 ("S3c S3 + chỉ chuyển phí cổng", "S3 + đối tác chịu phí cổng payOS 1%", [lean, setp("gw_borne", 0)]),
 ("S4 Tinh gọn + đòn bẩy doanh thu", "S3 + Club OS Pro 25% CLB × 299k; 2,5% MAU mua gói HLV/quý; đối tác chịu phí cổng 1%", [lean, levers]),
 ("S5 S4 + tăng trưởng", "S4 + người dùng × 1,5", [lean, levers, setp("scenario", 3)]),
]
H, Q, Lr, C = M["H"], M["Q"], M["L"], M["C"]
out = []
for name, desc, fns in SC:
    fn = f"sc_{name.split()[0]}.xlsx"; shutil.copy(BASE, fn)
    wb = load_workbook(fn)
    for f in fns: f(wb)
    wb.save(fn)
    r = subprocess.run([sys.executable, RECALC, fn, "120"], capture_output=True, text=True); assert '"total_errors": 0' in r.stdout, r.stdout
    v = load_workbook(fn, data_only=True)
    pl, hv, ro, cf = v["PL"], v["Hoa_von"], v["ROI_ROE"], v["Dong_tien"]
    res = dict(name=name, desc=desc,
        rev5=pl[f"AA{Lr['rev']}"].value, cost5=pl[f"AA{Lr['cogs']}"].value + pl[f"AA{Lr['opex']}"].value,
        ebitda5=pl[f"AA{Lr['ebitda']}"].value, ni_cum=ro[f"H{Q['ni']}"].value,
        cap=ro[f"G{Q['cap']}"].value, be_q=hv[f"C{H['be_q']}"].value, roi5=ro[f"C{Q['roi5']}"].value,
        roe5=ro[f"G{Q['roe']}"].value, be_est=hv[f"C{H['be_est']}"].value,
        y1cost=pl[f"W{Lr['cogs']}"].value + pl[f"W{Lr['opex']}"].value,
        ebitda_q=[pl[f"{c}{Lr['ebitda']}"].value for c in QL],
        roi_exit=ro[f"C{Q['roi_exit']}"].value, ltvcac=hv[f"C{H['ltvcac']}"].value,
        payback=hv[f"C{H['payback_q']}"].value, ni_y=[ro[f"{c}{Q['ni']}"].value for c in "CDEFG"])
    out.append(res); print(name, {k: (round(x/1e6) if isinstance(x, float) and abs(x) > 1000 else x) for k, x in res.items() if k not in ("desc", "ebitda_q")})
json.dump(out, open("scenarios.json", "w"), ensure_ascii=False, indent=1)
