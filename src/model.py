# -*- coding: utf-8 -*-
"""
AI 內容產業產品線 — 優先序評分 + 三年財務推估
輸出：model_out.json（供網頁使用）、scoring.md、finance.md
所有數字為「規劃推估」，假設集中在本檔，調整假設即可重算。
單位：新台幣（NT$）
"""
import json, os

OUT = os.path.dirname(os.path.abspath(__file__))

# ---------------------------------------------------------------- 1. 優先序評分
# 維度 1-5 分；難度與風險已轉為「可控性」正向計分
DIMS = [
    ("現金流速度", 0.30),   # 多快收到第一筆錢
    ("毛利潛力", 0.20),
    ("資產複用", 0.20),     # 能否沉澱為 IP／資產庫
    ("交付可控", 0.15),     # 反向：難度越低分越高
    ("風險可控", 0.15),
]
P = [
    ("合規 AI 精品短劇、連續影集", "精品影視開發", [2, 3, 4, 2, 3]),
    ("互動影游／VR 沉浸劇、文旅虛擬劇", "精品影視開發", [1, 3, 4, 1, 3]),
    ("劇組 B 端生產工具包", "精品影視開發", [4, 5, 5, 4, 5]),
    ("原創虛擬人物 IP 營運", "IP 生態", [2, 4, 5, 3, 4]),
    ("IP 衍生自動化內容", "IP 生態", [4, 4, 3, 4, 4]),
    ("IP 周邊自動化開發", "IP 生態", [4, 3, 2, 5, 4]),
    ("公開入門引流課程", "課程＆陪跑", [5, 3, 2, 5, 4]),
    ("專業進階班", "課程＆陪跑", [4, 5, 3, 4, 4]),
    ("顧問陪跑包", "課程＆陪跑", [4, 5, 4, 4, 4]),
    ("萌寵配套 AI 服務", "垂直生活應用", [3, 3, 3, 3, 3]),
    ("命理輔助工具、民俗內容", "垂直生活應用", [3, 4, 2, 4, 2]),
    ("品牌商業內容代工", "垂直生活應用", [4, 3, 2, 4, 4]),
    ("數位人直播系統＋代營運", "數位人＆直播", [4, 4, 3, 3, 3]),
    ("數位分身授權、動作庫定製", "數位人＆直播", [3, 4, 5, 2, 3]),
    ("人格對話套件、互動劇本包", "機器人＆機器寵物", [1, 5, 4, 2, 4]),
    ("海外選題／在地化／多語代工", "出海專線", [3, 4, 3, 3, 3]),
    ("視覺風格規範、前置自查工具", "配套風控", [5, 5, 5, 4, 4]),
]

rows = []
for name, cat, s in P:
    score = round(sum(v * w for v, (_, w) in zip(s, DIMS)), 2)
    rows.append({"name": name, "cat": cat, "s": s, "score": score})
rows.sort(key=lambda r: -r["score"])
for i, r in enumerate(rows, 1):
    r["rank"] = i
    r["tier"] = "P0" if i <= 5 else ("P1" if i <= 11 else "P2")
    # 建議啟動月
    r["start"] = {"P0": "M1–M3", "P1": "M4–M9", "P2": "M10+"}[r["tier"]]

# ---------------------------------------------------------------- 2. 財務推估（月度 36 個月）
def month_range(n=36):
    return list(range(1, n + 1))

def y_of(m):
    return 1 if m <= 12 else (2 if m <= 24 else 3)

# 單價（NT$）
PRICE = {
    "tool":    9800,        # 工具包訂閱 / 月 / 客戶
    "audit":   180000,      # 風格規範＋審查顧問 / 案
    "drama":   750000,      # 精品短劇代工 / 支（8–12 分鐘）
    "ipasset": 45000,       # IP 素材代工 / 案
    "avatar":  55000,       # 數位人代營運 / 月 / 家
    "course1": 3600,        # 公開課 / 人
    "course2": 28000,       # 進階班 / 人
    "license": 250000,      # Y2 起：IP 授權 / 案
    "overseas": 380000,     # Y2 起：海外改編＋多語包 / 支
    "pet":     60000,       # Y2 起：寵物影像專案 / 案
}

# 單位數（逐月）
def units(m):
    y = y_of(m)
    mm = ((m - 1) % 12) + 1
    tool_clients = [0, 1, 1, 2, 2, 3, 3, 4, 4, 5, 5, 6][mm - 1]
    avatars      = [0, 0, 1, 1, 1, 2, 2, 2, 3, 3, 4, 4][mm - 1]
    u = {
        "tool": tool_clients,
        "audit": 1 if mm >= 2 else 0,
        "drama": 1 if mm in (5, 8, 11) else 0,
        "ipasset": 2 if mm >= 2 else 0,
        "avatar": avatars,
        "course1": 25 if mm in (3, 5, 7, 9, 11, 12) else 0,
        "course2": 12 if mm in (6, 11) else 0,
        "license": 0, "overseas": 0, "pet": 0,
    }
    if y == 1:
        return u
    # Y2 / Y3：既有線性放大 + 新線啟動
    k = 2.1 if y == 2 else 1.8          # 年增長倍數
    base = {kk: v * k for kk, v in u.items()}
    base["tool"] = round(tool_clients * (2.6 if y == 2 else 1.9))
    base["avatar"] = round(avatars * (2.2 if y == 2 else 1.8))
    base["drama"] = (2 if mm in (3, 6, 9, 12) else 0) if y == 2 else (3 if mm in (2, 5, 8, 11) else 0)
    base["audit"] = 2 if y == 2 else 2
    base["ipasset"] = 4 if y == 2 else 6
    base["course1"] = 30 if mm in (3, 6, 9, 12) else 0
    base["course2"] = 15 if mm in (4, 8, 12) else 0
    base["license"] = 1 if (y == 2 and mm in (6, 12)) else (2 if (y == 3 and mm in (3, 9)) else 0)
    base["overseas"] = 1 if (y == 2 and mm in (7, 11)) else (2 if (y == 3 and mm in (3, 7, 11)) else 0)
    base["pet"] = 2 if y == 2 else 4
    return base

# 成本假設
COST = {
    "headcount": {1: 5, 2: 8, 3: 11},
    "salary": 65000,          # 每人每月全載成本
    "cogs_rate": 0.12,        # 算力／配音／外包，佔代工型收入
    "software": 40000,        # 軟體、雲、素材授權 / 月
    "marketing": 0.08,        # 佔營收
    "rent": 60000,            # 場地 / 月
    "capex": 25000,           # 器材攤提 / 月
    "admin": 30000,           # 法務、會計、保險 / 月
}
# 代工型收入（計入變動成本）
SERVICE_KEYS = {"drama", "ipasset", "audit", "avatar", "overseas", "pet"}

months = []
for m in month_range():
    y = y_of(m)
    u = units(m)
    rev = {k: u[k] * PRICE[k] for k in u}
    total_rev = sum(rev.values())
    service_rev = sum(rev[k] for k in SERVICE_KEYS)
    cogs = service_rev * COST["cogs_rate"]
    people = COST["headcount"][y] * COST["salary"]
    mkt = total_rev * COST["marketing"]
    opex = people + COST["software"] + mkt + COST["rent"] + COST["capex"] + COST["admin"]
    ebitda = total_rev - cogs - opex
    months.append({"m": m, "y": y, "rev": round(total_rev), "rev_by": {k: round(v) for k, v in rev.items()},
                   "cogs": round(cogs), "opex": round(opex), "ebitda": round(ebitda)})

years = {}
for y in (1, 2, 3):
    ms = [x for x in months if x["y"] == y]
    rev = sum(x["rev"] for x in ms)
    cogs = sum(x["cogs"] for x in ms)
    opex = sum(x["opex"] for x in ms)
    ebitda = sum(x["ebitda"] for x in ms)
    years[y] = {"rev": rev, "cogs": cogs, "opex": opex, "ebitda": ebitda,
                "gm": round((rev - cogs) / rev * 100, 1),
                "ebitda_margin": round(ebitda / rev * 100, 1)}

# 損益兩平月
be = next((x["m"] for x in months if x["ebitda"] > 0), None)

# 情境分析：營收 ±%，成本結構不變（人力為固定，不隨營收縮減）
scen = {}
for name, factor in [("保守", 0.75), ("基準", 1.0), ("樂觀", 1.15)]:
    s = {}
    for y in (1, 2, 3):
        ms = [x for x in months if x["y"] == y]
        rev = sum(x["rev"] for x in ms) * factor
        cogs = sum(x["cogs"] for x in ms) * factor
        opex = sum(x["opex"] for x in ms)
        s[str(y)] = {"rev": round(rev), "ebitda": round(rev - cogs - opex),
                     "margin": round((rev - cogs - opex) / rev * 100, 1),
                     "fixed_opex": sum(COST["software"] + COST["rent"] + COST["capex"] + COST["admin"]
                                       + COST["headcount"][y] * COST["salary"] for _ in ms)}
    scen[name] = s
first_pos = {}
for name, factor in [("保守", 0.75), ("基準", 1.0), ("樂觀", 1.15)]:
    first_pos[name] = next((x["m"] for x in months if x["rev"] * factor - x["cogs"] * factor - x["opex"] > 0), None)


# 收入結構（Y1）
y1_by = {}
for k in PRICE:
    y1_by[k] = sum(x["rev_by"].get(k, 0) for x in months if x["y"] == 1)

out = {"rows": rows, "months": months, "years": {str(k): v for k, v in years.items()},
       "price": PRICE, "cost": COST, "breakeven_month": be, "y1_by": y1_by,
       "scenarios": scen, "scenario_first_pos": first_pos,
       "assumptions": {
           "currency": "NT$",
           "period": "Y1=2027、Y2=2028、Y3=2029（會計年度自 1 月起算）",
           "note": "全部為規劃推估，非承諾；單價需以實際報價與成交驗證。"
       }}

with open(os.path.join(OUT, "model_out.json"), "w", encoding="utf-8") as f:
    json.dump(out, f, ensure_ascii=False, indent=1)

# ---------------------------------------------------------------- 3. Markdown 產出
def n(x):
    return f"{x:,.0f}"

lines = ["# 產品線優先序評分（加權）", "",
         "權重：現金流速度 30%／毛利潛力 20%／資產複用 20%／交付可控 15%／風險可控 15%（難度與風險已反向計分，5＝最可控）", "",
         "| # | 產品線 | 分類 | 現金流 | 毛利 | 資產 | 交付 | 風險 | 加權分 | 梯隊 | 建議啟動 |",
         "| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |"]
for r in rows:
    s = r["s"]
    lines.append(f"| {r['rank']} | {r['name']} | {r['cat']} | {s[0]} | {s[1]} | {s[2]} | {s[3]} | {s[4]} | **{r['score']}** | {r['tier']} | {r['start']} |")
with open(os.path.join(OUT, "scoring.md"), "w", encoding="utf-8") as f:
    f.write("\n".join(lines) + "\n")

fl = ["# 三年財務推估（NT$）", "",
      "| 項目 | Y1 2027 | Y2 2028 | Y3 2029 |", "| --- | --- | --- | --- |"]
for label, key in [("營業收入", "rev"), ("變動成本（算力／外包）", "cogs"), ("營業費用", "opex"), ("稅前營業利益（EBITDA）", "ebitda")]:
    fl.append(f"| {label} | {n(years[1][key])} | {n(years[2][key])} | {n(years[3][key])} |")
fl.append(f"| 毛利率 | {years[1]['gm']}% | {years[2]['gm']}% | {years[3]['gm']}% |")
fl.append(f"| 營業利益率 | {years[1]['ebitda_margin']}% | {years[2]['ebitda_margin']}% | {years[3]['ebitda_margin']}% |")
fl += ["", "## Y1 收入結構", "", "| 收入線 | 金額 | 占比 |", "| --- | --- | --- |"]
y1_total = years[1]["rev"]
LABELS = {"tool": "劇組工具包訂閱", "audit": "風格規範＋審查顧問", "drama": "精品短劇代工",
          "ipasset": "IP 素材代工", "avatar": "數位人代營運", "course1": "公開入門課",
          "course2": "專業進階班", "license": "IP 授權", "overseas": "海外多語代工", "pet": "寵物影像"}
for k, v in sorted(y1_by.items(), key=lambda x: -x[1]):
    fl.append(f"| {LABELS[k]} | {n(v)} | {v / y1_total * 100:.1f}% |")
fl += ["", f"損益兩平月：M{be}", "",
       "## 假設", "", "| 項目 | 假設 |", "| --- | --- |"]
fl += [f"| 工具包訂閱 | NT$ {n(PRICE['tool'])}／月／客戶 |",
       f"| 風格規範＋審查顧問 | NT$ {n(PRICE['audit'])}／案 |",
       f"| 精品短劇代工 | NT$ {n(PRICE['drama'])}／支（8–12 分鐘） |",
       f"| IP 素材代工 | NT$ {n(PRICE['ipasset'])}／案 |",
       f"| 數位人代營運 | NT$ {n(PRICE['avatar'])}／月／家 |",
       f"| 公開課／進階班 | NT$ {n(PRICE['course1'])}／人、NT$ {n(PRICE['course2'])}／人 |",
       f"| 人力 | Y1 {COST['headcount'][1]} 人 → Y2 {COST['headcount'][2]} → Y3 {COST['headcount'][3]}，全載 NT$ {n(COST['salary'])}／人月 |",
       f"| 變動成本 | 代工型收入 {int(COST['cogs_rate']*100)}% |",
       f"| 行銷 | 營收 {int(COST['marketing']*100)}% |",
       f"| 固定費用 | 軟體 {n(COST['software'])}＋場地 {n(COST['rent'])}＋攤提 {n(COST['capex'])}＋行政 {n(COST['admin'])}／月 |"]
with open(os.path.join(OUT, "finance.md"), "w", encoding="utf-8") as f:
    f.write("\n".join(fl) + "\n")

sl = ["", "## 情境分析", "", "| 情境 | Y1 營收 | Y1 EBITDA | Y2 營收 | Y2 EBITDA | Y3 營收 | Y3 EBITDA | 首次單月轉正 |", "| --- | --- | --- | --- | --- | --- | --- | --- |"]
for name in ("保守", "基準", "樂觀"):
    s = scen[name]
    sl.append(f"| {name} | {n(s['1']['rev'])} | {n(s['1']['ebitda'])}（{s['1']['margin']}%） | {n(s['2']['rev'])} | {n(s['2']['ebitda'])}（{s['2']['margin']}%） | {n(s['3']['rev'])} | {n(s['3']['ebitda'])}（{s['3']['margin']}%） | M{first_pos[name] or '-'} |")
with open(os.path.join(OUT, "finance.md"), "a", encoding="utf-8") as f:
    f.write("\n".join(sl) + "\n")


print("Y1", years[1])
print("Y2", years[2])
print("Y3", years[3])
print("breakeven M", be)
print("Y1 mix", {k: round(v / y1_total * 100, 1) for k, v in y1_by.items()})
print("\nTOP")
for r in rows[:8]:
    print(r["rank"], r["tier"], r["score"], r["name"])
