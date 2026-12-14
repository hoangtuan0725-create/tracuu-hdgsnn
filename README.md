# Tra cứu HĐGSNN

Tra cứu Danh mục tạp chí khoa học được tính điểm năm 2025 của 28 Hội đồng Giáo sư ngành, liên ngành
(Quyết định số 26/QĐ-HĐGSNN ngày 11/7/2025). Gõ hoặc dán tên tạp chí, ISSN: gợi ý hiện ngay, xếp từ
khớp nhất; bấm để xem Hội đồng, mức điểm và mở PDF gốc đúng trang.

## Sửa dữ liệu hoặc giao diện

Mỗi lần lưu thay đổi (commit) vào nhánh `main`, GitHub Actions tự dựng lại database và cập nhật trang
sau khoảng 1–2 phút. Xem tiến trình ở tab **Actions**.

| Muốn sửa | Sửa file |
|---|---|
| Một dòng tạp chí (tên, ISSN, điểm…) | `TraCuu/ocr_json/<số HĐ>.json` (HĐ 1 chia làm `1a.json`, `1b.json`) |
| Chuyên ngành, ghi chú của Hội đồng | cùng file, các mục `specializations`, `notes` |
| Giao diện, cách so khớp | `TraCuu/index.html` |
| Cách dựng database | `TraCuu/build_db.py` |

Sửa ngay trên web: mở file → biểu tượng bút chì → sửa → **Commit changes**.

Mỗi dòng trong `rows`:

```json
{"page": 2, "section": "b) Danh mục tạp chí được tính điểm", "tt": "5.",
 "name": "Acta Mathematica Vietnamica", "issn": "0251-4184", "type": "Tạp chí",
 "publisher": "Viện Hàn lâm Khoa học và Công nghệ Việt Nam",
 "score": "0 – 1,0; 0 – 1,25 từ 2020", "other": {}}
```

`page` là số trang trong file PDF của Hội đồng đó (để nút "Trang N" mở đúng chỗ).

## Chạy trên máy

```bash
python TraCuu/build_db.py
python -m http.server 8000
```

rồi mở http://localhost:8000.

Dữ liệu được chép (OCR) từ bản scan; chỗ bản gốc in sai được giữ nguyên như in.
