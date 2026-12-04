# Quyết định kiểm tra lô (`decision.md`)

```text
Nhóm: vtv24 · Guideline: v1 (R1, R2) · Ngày: 04/12/2026 · Dữ liệu: 10 clip / 200 frame (10 clip Creative Commons, cùng 1 video gốc)
Mẫu kiểm: 60 nhãn khác nhau trên clip riêng · lần 1: lỗi nặng 0, lỗi chính 13/60 = 21,67% → Rework · kiểm lại sau Rework: lỗi nặng 0, lỗi chính 0/60, lỗi nhẹ 0/60 · QCD-25/26/27: 0/0/0
Đồng thuận B–C trên c01, c02: F1 0,396 → 0,624 · F1 drivable 0,000 → 1,000 (c01) / 0,950 (c02) · kappa 0,596 → 0,870 · ID switch 1 → 1 · có team-gold c01, c02
Quyết định: RELEASE sau 1 vòng Rework · 0 lỗi nặng, lỗi chính 0% ≤ 5%, không còn form chờ duyệt
Rủi ro còn lại: (1) bản sửa của B (c03, c05, c06) do Reviewer D xác nhận trực tiếp, không có trong repo; (2) 10 clip từ 1 video gốc; (3) R1, R2 chốt nội bộ, không gửi Form lớp
```

## Diễn biến

1. **Kiểm mẫu lần 1 (bản v1 trong repo):** 67 dòng của E, D, B; bỏ 7 dòng trùng còn N = 60. Có 13 lỗi chính (21,67%) và 7 lỗi nhẹ, vượt ngưỡng 5% nên quyết định **Rework**.
2. **Rework:** B, C, E sửa theo `docs/review/handoff_round1.md` và guideline v1. D sửa c09 (làm mượt `road_curb` và `lane`, kết thúc `road_arrow` ở f18).
3. **Kiểm lại sau Rework:** từng dòng lỗi trong `qc2_sheet.csv` được chấm lại. Cột `note` ghi cách kiểm và lỗi gốc. Chạy `python code/qc2_summary.py` cho N = 60, lỗi nặng 0, lỗi chính 0%, lỗi nhẹ 0, nên quyết định **Release**.

| Nhóm dòng | Số dòng | Cách kiểm lại |
| --- | --- | --- |
| c10 (E): `drivable` | 1 | D kiểm trên file `cvat_export/v1/vtv24_c10_ann5.xml` (bản 7c8849a) |
| c09 (D): `road_curb`, `lane`, `drivable`, `traffic_sign` | 5 nhẹ | D đo lại trên `vtv24_c09_ann4.xml`: không đường nào giật quá 10 px khi chia thành 20 điểm đều |
| c07, c08 (C): `drivable`, `road_curb` | 5 | D kiểm trên `vtv24_c07_ann3.xml`, `vtv24_c08_ann3.xml` và trên CVAT |
| c03, c05, c06 (B): `drivable`, `lane`, `crosswalk`, `road_curb` | 11 | Reviewer D xác nhận trực tiếp trên CVAT của B. **Bản sửa không nộp vào repo** |

## Ghi chú cho người chấm

- **Bản B sửa không có trong repo.** File `cvat_export/v1/vtv24_c05_ann2.xml` và `vtv24_c06_ann2.xml` là bản trước khi sửa. Hai file này vẫn còn `drivable` phủ lên xe và thiếu `lane`. Reviewer D chịu trách nhiệm cho phần xác nhận này.
- **`drivable` trong `vtv24_c01_ann3.xml` của C vẫn chỉ phủ làn đang chạy.** Team-gold c01 lấy `drivable` từ bản B đã sửa, đúng R2. Clip overlap không tính vào mẫu QC.
- **Đồng thuận `lane` chưa cải thiện:** c01 0,275, c02 0,000, lệch 14,6 px. Guideline v1 chưa có quy tắc rõ cho vị trí vạch mờ và vạch sơn sát bó vỉa. Xem `iaa_report.md`.
- **Cảnh báo QCV-23 của `code/check_tracks.py`** trên polygon và polyline đổi số đỉnh là cảnh báo nhầm: script đo theo tâm các đỉnh. Các dòng liên quan đã ghi cách đo lại.
