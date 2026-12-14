# -*- coding: utf-8 -*-
"""Gộp kết quả OCR (JSON) thành database: SQLite + CSV + data.js cho web tra cứu.

Cách dùng:  python build_db.py <thư_mục_ocr_json>
(mặc định đọc ./ocr_json)
"""
import csv, glob, json, os, re, sqlite3, sys, unicodedata

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
SRC = sys.argv[1] if len(sys.argv) > 1 else os.path.join(HERE, "ocr_json")


def pdf_for(no):
    for f in os.listdir(ROOT):
        if f.lower().endswith(".pdf") and re.match(rf"^{no}-", f):
            return f
    return ""


def norm(s):
    s = unicodedata.normalize("NFD", s or "")
    s = "".join(c for c in s if unicodedata.category(c) != "Mn")
    s = s.replace("đ", "d").replace("Đ", "D").lower().replace("&", " and ")
    s = re.sub(r"[^a-z0-9]+", " ", s)
    return re.sub(r"\s+", " ", s).strip()


councils = {}
for path in sorted(glob.glob(os.path.join(SRC, "*.json"))):
    name = os.path.basename(path)
    if not re.match(r"^\d+[a-z]?\.json$", name):
        continue
    d = json.load(open(path, encoding="utf-8"))
    no = int(d["council_no"])
    c = councils.setdefault(no, {"no": no, "council": "", "specializations": [], "notes": [], "rows": [], "pdf": pdf_for(no)})
    if d.get("council") and not c["council"]:
        c["council"] = d["council"].strip()
    for s in d.get("specializations") or []:
        if s not in c["specializations"]:
            c["specializations"].append(s)
    c["notes"] += [n for n in d.get("notes") or [] if n not in c["notes"]]
    for r in d.get("rows") or []:
        # bảng "Nhà xuất bản uy tín" không phải tạp chí -> chuyển vào ghi chú
        if re.search(r"NHÀ XUẤT BẢN", (r.get("section") or "").upper()):
            pubs = c.setdefault("_pubs", {})
            pubs.setdefault(r["section"], []).append(r.get("name", ""))
        else:
            c["rows"].append(r)
for c in councils.values():
    for sec, names in c.pop("_pubs", {}).items():
        c["notes"].append(f"{sec}: " + "; ".join(n for n in names if n))

for c in councils.values():
    c["rows"].sort(key=lambda r: int(r.get("page") or 0))  # ổn định theo trang

out_db = os.path.join(HERE, "hdgsnn_2025.sqlite")
if os.path.exists(out_db):
    os.remove(out_db)
db = sqlite3.connect(out_db)
db.executescript("""
CREATE TABLE council(no INTEGER PRIMARY KEY, name TEXT, specializations TEXT, notes TEXT, pdf TEXT);
CREATE TABLE journal(id INTEGER PRIMARY KEY, council_no INTEGER REFERENCES council(no), page INTEGER,
  section TEXT, tt TEXT, name TEXT, issn TEXT, type TEXT, publisher TEXT, score TEXT, other TEXT, name_norm TEXT);
CREATE INDEX ix_name ON journal(name_norm);
""")
flat = []
for no in sorted(councils):
    c = councils[no]
    db.execute("INSERT INTO council VALUES(?,?,?,?,?)", (no, c["council"], "\n".join(c["specializations"]), "\n".join(c["notes"]), c["pdf"]))
    for r in c["rows"]:
        other = r.get("other") or {}
        rec = dict(council_no=no, page=int(r.get("page") or 0), section=r.get("section", ""), tt=r.get("tt", ""),
                   name=(r.get("name") or "").strip(), issn=r.get("issn", ""), type=r.get("type", ""),
                   publisher=r.get("publisher", ""), score=r.get("score", ""),
                   other="; ".join(f"{k}: {v}" for k, v in other.items() if v))
        db.execute("INSERT INTO journal(council_no,page,section,tt,name,issn,type,publisher,score,other,name_norm) VALUES(?,?,?,?,?,?,?,?,?,?,?)",
                   (*rec.values(), norm(rec["name"])))
        flat.append(rec)
db.commit()
db.close()

with open(os.path.join(HERE, "danh_muc_hdgsnn_2025.csv"), "w", encoding="utf-8-sig", newline="") as f:
    w = csv.writer(f)
    w.writerow(["Số HĐ", "Hội đồng", "Trang PDF", "Mục", "TT", "Tên tạp chí", "ISSN", "Loại", "Cơ quan xuất bản", "Điểm", "Khác"])
    for r in flat:
        w.writerow([r["council_no"], councils[r["council_no"]]["council"], r["page"], r["section"], r["tt"], r["name"],
                    r["issn"], r["type"], r["publisher"], r["score"], r["other"]])

payload = {
    "councils": {str(k): {kk: v for kk, v in c.items() if kk != "rows"} for k, c in councils.items()},
    "rows": [[r["council_no"], r["page"], r["section"], r["tt"], r["name"], r["issn"], r["type"], r["publisher"], r["score"], r["other"]] for r in flat],
}
with open(os.path.join(HERE, "data.js"), "w", encoding="utf-8") as f:
    f.write("window.HDGS_DATA = ")
    json.dump(payload, f, ensure_ascii=False, separators=(",", ":"))
    f.write(";\n")

print(f"{len(councils)} hội đồng, {len(flat)} dòng")
for no in sorted(councils):
    print(f"  HĐ {no:>2}: {len(councils[no]['rows']):>4} dòng  {councils[no]['council']}")
