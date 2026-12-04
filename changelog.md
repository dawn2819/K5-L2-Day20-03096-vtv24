# Nhật ký thay đổi Guideline (`changelog.md`)

- **Nhóm (`teamX`):** `vtv24` (tiền tố file hiện tại: `teamA`)
- **Ngày:** 04/12/2026
- **Phụ trách Round 1 (10:05–11:50):** E (Bùi Thảo Linh)
- **Bàn giao Round 2 (11:50–12:10):** B (Vũ Văn Đằng)

> [!IMPORTANT]
> Không sửa quy tắc bằng lời nói (`-5` điểm). Mọi thay đổi trong `guideline_v1.pdf` **bắt buộc** phải đi qua Google Form và ghi kèm mã `cr_id` (`CR-nhóm-số`) được coach `Approve`.

---

## Phiên bản `v0` (Baseline · Round 1)

- **File xuất:** [guideline_v0.pdf](guideline_v0.pdf) (1 trang A4, tổng hợp từ [guideline_v0.md](guideline_v0.md) và đóng góp 5 quy tắc video của vai A)
- **5 lớp chính Road v2.0 đã chọn:** `drivable` (`10/10` clip), `lane` (`8/10` rõ + `2/10` mờ/che), `road_curb` (`10/10` clip), `traffic_light` (`3/10` giao lộ), `traffic_sign` (`7/10` clip); chuẩn thuộc tính tiếng Việt theo [cvat_labels.json](cvat_labels.json).
- **Vùng loại trừ ban đầu:** Chữ ngày/giờ, tốc độ, GPS in trên hình; nắp capo, tay lái/gương; vết bẩn/phản chiếu kính; biển báo in trên thân xe buýt/tải; không gán xe máy, ô tô, xe buýt, người đi bộ, xe đạp (chỉ bật cờ `occluded`).
- **Tiến độ sau T2 & gom T3:**
  - Hoàn tất [prelabel_report.md](prelabel_report.md) với số đếm `c03` của B (`id=0..4`) và `prelabel_eval.py` (`accept=2 [13.3%], edit=3 [20.0%], delete=10 [66.7%], missed=4, ID switch=0`).
  - Đã gom **`9/14` XML** trong `cvat_export/v0/` (B: `4` file; C bản `vietanhngx`: `4` file; E: `1` file). Đã đo cặp **`B–C`** ở [iaa_report.md](iaa_report.md) (`c01 F1=0.291`, `c02 F1=0.500`).
  - E (Bùi Thảo Linh) đã kiểm trước **`33` track** (`>= 30` nhãn) từ 4 clip riêng đã có XML (`c05`: 8, `c06`: 13, `c07`: 7, `c08`: 5) vào [qc2_sheet.csv](qc2_sheet.csv) (`28 dat`, `5 loi` gồm `c07` track `1,2,4,5` và `c08` track `4`).
- **Câu hỏi mở / ca đề xuất chờ xử lý ở Task 5:** Đã ghi nhận `8` ca vào [edge_cases.csv](edge_cases.csv) (`EC-01..08`), kèm nháp **Form #2** của B (`EC-03`) và **`3` ảnh bằng chứng làm mờ sẵn** trong `reports/evidence/` (`ec01_ec04_c10_blur.jpg`, `ec02_ec08_c01_f10_blur.jpg`, `ec05_07_c03_f00_blur.jpg` cùng 2 ảnh của B), chờ D kiểm `QCD-26` và A/C gửi thêm form.

---

## Phiên bản `v1` (Cập nhật sau Task 5 · 11:50)

- **File xuất:** `guideline_v1.pdf` *(chưa phát — chờ kết quả duyệt Form từ coach)*
- **Nguyên tắc:** Chỉ đưa các đề xuất đã được coach đánh dấu **`Approve`** vào `v1`; các ca `Need info` hoặc `Reject` vẫn giữ quy tắc hiện hành.

| Ngày/Giờ | Mã form (`cr_id`) | Mã ca (`case_id`) | Loại ca (`B`/`C`/`D`) | Mục thay đổi trong guideline | Quy tắc cũ → Quy tắc mới (kiểm tra được) | Lớp / Số track chịu ảnh hưởng | Trạng thái | Người cập nhật |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| *(Chờ T5)* | | | | | | | | `E` |

---

## Theo dõi form chưa duyệt / bị từ chối (Bàn giao cho B lúc 11:50)

- *Ghi các form `Need info` (đang bổ sung chứng cứ) hoặc `Reject` (giữ quy tắc hiện hành) để B nắm rõ trước khi áp quy tắc `Hold / Rework / Release` ở Task 6.*

| Mã form (`cr_id`) | Mã ca (`case_id`) | Người đề xuất | Trạng thái (`Need info` / `Reject`) | Nhận xét của coach / Thiếu chứng cứ gì | Hành động hiện tại |
| --- | --- | --- | --- | --- | --- |
| *(Chờ T5)* | | | | | `Giữ quy tắc v0` |
