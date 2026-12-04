# Nhật ký thay đổi Guideline (`changelog.md`)

- **Nhóm (`teamX`):** `vtv24` (tiền tố file hiện tại: `teamA`)
- **Ngày:** 04/12/2026
- **Phụ trách Round 1 (10:05–11:50):** E (Bùi Thảo Linh · `2A202603093`)
- **Bàn giao Round 2 (11:50–12:10):** B (Vũ Văn Đằng)

> [!IMPORTANT]
> Không sửa quy tắc bằng lời nói (`-5` điểm). Mọi thay đổi trong `guideline_v1.pdf` **bắt buộc** phải đi qua Google Form và ghi kèm mã `cr_id` (`CR-nhóm-số`) được coach `Approve`.

---

## Phiên bản `v0` (Baseline · Round 1)

- **File xuất:** [guideline_v0.pdf](guideline_v0.pdf) (1 trang A4, tổng hợp từ [guideline_v0.md](docs/guideline/guideline_v0.md) và đóng góp 5 quy tắc video của vai A)
- **5 lớp chính Road v2.0 đã chọn:** `drivable` (`10/10` clip), `lane` (`8/10` rõ + `2/10` mờ/che), `road_curb` (`10/10` clip), `traffic_light` (`3/10` giao lộ), `traffic_sign` (`7/10` clip); chuẩn thuộc tính tiếng Việt theo [cvat_labels.json](cvat_labels.json).
- **Vùng loại trừ ban đầu:** Chữ ngày/giờ, tốc độ, GPS in trên hình; nắp capo, tay lái/gương; vết bẩn/phản chiếu kính; biển báo in trên thân xe buýt/tải; không gán xe máy, ô tô, xe buýt, người đi bộ, xe đạp (chỉ bật cờ `occluded`).
- **Tiến độ sau T2 & gom T3:**
  - Hoàn tất [prelabel_report.md](prelabel_report.md) với số đếm `c03` của B (`id=0..4`) và `prelabel_eval.py` (`accept=2 [13.3%], edit=3 [20.0%], delete=10 [66.7%], missed=4, ID switch=0`).
  - Đã gom **`9/14` XML** trong `cvat_export/v0/` (B: `4` file; C bản `vietanhngx`: `4` file; E: `1` file). Đã đo cặp **`B–C`** ở [iaa_report.md](iaa_report.md) (`c01 F1=0.291`, `c02 F1=0.500`).
  - E (Bùi Thảo Linh) đã kiểm trước **`33` track** (`>= 30` nhãn) từ 4 clip riêng đã có XML (`c05`: 8, `c06`: 13, `c07`: 7, `c08`: 5) vào [qc2_sheet.csv](qc2_sheet.csv) (`28 dat`, `5 loi` gồm `c07` track `1,2,4,5` và `c08` track `4`).
- **Câu hỏi mở / ca đề xuất chờ xử lý ở Task 5:** Đã ghi nhận `8` ca vào [edge_cases.csv](edge_cases.csv) (`EC-01..08`), kèm nháp **Form #2** của B (`EC-03`) và **`3` ảnh bằng chứng làm mờ sẵn** trong `reports/evidence/` (`ec01_ec04_c10_blur.jpg`, `ec02_ec08_c01_f10_blur.jpg`, `ec05_07_c03_f00_blur.jpg` cùng 2 ảnh của B), chờ D kiểm `QCD-26` và A/C gửi thêm form.

---

## Phiên bản `v1` (Cập nhật sau Task 5 · 11:50)

- **File xuất:** [guideline_v1.pdf](guideline_v1.pdf) (1 trang A4, nguồn [guideline_v1.md](docs/guideline/guideline_v1.md) / [guideline_v1.html](docs/guideline/guideline_v1.html)) · phát lúc 04/12/2026 (E)
- **Cập nhật 20:40:** `R2` đã đổi theo D (`c3b275f`): vạch sơn đứt/liền **không** còn là ranh giới `drivable`; chỉ dừng ở mép đường / dải phân cách cứng. `edge_cases.csv` lấy bản của D (R2 = `EC-03`, R1 = `EC-09`).
- **Nguồn thay đổi:** [review_D_round1.md](docs/review/review_D_round1.md) (đề xuất `CR-1`, `CR-2` của Reviewer D) và [handoff_round1.md](docs/review/handoff_round1.md). Theo handoff, **nhóm chưa gửi Google Form** cho 2 đề xuất này nên cột `cr_id` ghi mã nội bộ của D; khi gửi Form lớp xong phải điền `cr_id` thật (`CR-vtv24-NN`) vào đây.
- **Số liệu bằng chứng** đếm lại bằng XML trong `cvat_export/v0/` (E chạy ngày 04/12/2026).
- **Hệ quả lên `qc2_sheet.csv`:** `QC-E-01` (`c05` `drivable`) và `QC-E-09` (`c06` `drivable`) đổi `dat → loi` (`QCV-24`, chính) theo `R1`/`R2` → mẫu E còn `26 dat / 7 loi` (`6` lỗi chính) trên `33` nhãn.

| Ngày/Giờ | Mã form (`cr_id`) | Mã ca (`case_id`) | Loại ca (`B`/`C`/`D`) | Mục thay đổi trong guideline | Quy tắc cũ → Quy tắc mới (kiểm tra được) | Lớp / Số track chịu ảnh hưởng | Lý do & bằng chứng (clip + số liệu) | Nguồn | Trạng thái | Người cập nhật |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| 04/12/2026 | `CR-1` *(nội bộ D — chưa có `cr_id` Form lớp)* | `EC-09` | `B` | Mục 1, 1.1 (`R1`), quy tắc 2 (`occluded`) | v0: *"khi xe che phần tử đường, giữ nhãn và bật `occluded`"* (không nói rõ có áp dụng `drivable`) → v1: **`drivable` không bật `occluded`**; kiểm: `0%` shape `drivable` có `occluded=1` | `drivable`: B `4` track / `80` shape (`c01, c02, c05, c06`); E `1` track / `7` shape (`c10`) | B bật `occluded` ở `80/80` shape `drivable` (`100%`); C `0/80` (`c01, c02, c07, c08`), D `0/20` (`c09`), E `7/20` (`35%`, `c10`). Polygon đã vẽ vòng tránh xe nên cờ này thừa và gây hai cách hiểu | `docs/review/review_D_round1.md` | Áp dụng (nhóm chốt) · E đã sửa `c10` → `cvat_export/v1/vtv24_c10_ann5.xml` (`7` shape `1→0`); B chưa sửa | `E` |
| 04/12/2026 | `CR-2` *(nội bộ D — chưa có `cr_id` Form lớp)* | `EC-03` | `B` | Mục 1.1 (`R2`), mục 4 ca mở | v0: *"vùng xe chạy được (polygon)"* → v1: **toàn bộ mặt đường xe chạy được giữa hai mép đường hoặc dải phân cách cứng, kể cả ngược chiều; vạch sơn không làm ranh giới; luôn khoét vòng tránh xe và người** | `drivable`: C `2` track phải mở rộng (`c01, c07`) + `2` track soát lại (`c02, c08`); B, D giữ phạm vi; E `1` track (`c10`) vẽ lại khoét vòng tránh xe | B–C `F1(drivable)=0.000` ở cả `c01` (`IoU TB=0.476`) và `c02` (`IoU TB=0.372`). Diện tích `drivable` TB của C chỉ bằng `0.498×` B ở `c01` (`82 820` vs `166 281 px²`) và `0.589×` ở `c02`; C ở `c07`/`c08` chỉ `8.4%`/`9.7%` ảnh, trong khi B (`c05, c06`), D (`c09`), E (`c10`) phủ `26.1–31.5%` ảnh | `docs/review/review_D_round1.md` | Áp dụng (nhóm chốt) · chờ C mở rộng · **E đã vẽ lại `c10`** (20/20 keyframe, khoét quanh 9–13 xe/frame bằng mask YOLOv8x-seg rồi soát trên frame; diện tích `drivable` TB `289 870 → 273 359 px²`; `code/round2/redraw_c10_drivable.py`) | `E` |

---

## Theo dõi form chưa duyệt / bị từ chối (Bàn giao cho B lúc 11:50)

- *Ghi các form `Need info` (đang bổ sung chứng cứ) hoặc `Reject` (giữ quy tắc hiện hành) để B nắm rõ trước khi áp quy tắc `Hold / Rework / Release` ở Task 6.*

| Mã form (`cr_id`) | Mã ca (`case_id`) | Người đề xuất | Trạng thái (`Need info` / `Reject`) | Nhận xét của coach / Thiếu chứng cứ gì | Hành động hiện tại |
| --- | --- | --- | --- | --- | --- |
| *(chưa gửi)* | `EC-03` (Form #2 nháp của B) | B | Chưa gửi | **Mâu thuẫn với `R1`/`R2`** — nháp đề xuất *"kéo thẳng qua xe, bật `occluded=1`"*, ngược với quy tắc nhóm vừa chốt | **Không gửi bản nháp này**; nếu gửi, viết lại theo `R1`/`R2` |
| *(chưa gửi)* | `EC-01`, `EC-02`, `EC-04`, `EC-05..08` | A/B/C | Chưa gửi | Chưa có phản hồi coach | `Giữ quy tắc v0` |
