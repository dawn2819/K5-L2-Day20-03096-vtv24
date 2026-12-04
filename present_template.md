# Khuôn 5 Slide Thuyết Trình (`present_template.md`)

- **Thời lượng:** 4 phút (~45 giây/slide) + 1 phút hỏi đáp · **File nộp:** `present.pdf` (đúng 5 trang)
- **Lưu ý bắt buộc:**
  - Mọi kết luận phải có **số liệu cụ thể** (tránh "khoảng", "chắc là" — thiếu số liệu bị `-5` điểm).
  - Mọi ảnh frame đưa vào slide **phải làm mờ biển số, mặt người và che GPS** (D kiểm trước khi xuất `present.pdf`).
  - Nếu dùng bản HTML (`present_template.html`), điền nội dung vào 5 thẻ `<section class="slide">` rồi xuất PDF từ trình duyệt (`Ctrl+P` → Save as PDF, Margins: None, Background graphics: On) để ra đúng `present.pdf` 5 trang 16:9.

---

## Slide 1 · Dữ liệu & Pre-label *(Phụ trách: **A** · ~45″)*

- **Tổng quan dữ liệu thu thập (10:05):**
  - Tổng clip/frame hợp lệ: `[10]` clip / `[200]` frame (`20` frame/clip, `1280 px`)
  - Nguồn (`sources.csv`): `[ ]` tự quay · `[ ]` dashcam người thân · `[ ]` Creative Commons
  - Phân bố 4 loại cảnh bắt buộc: `[ ]` giao lộ có đèn · `[ ]` vạch rõ · `[ ]` hẻm/vạch mờ · `[ ]` nhiều biển *(ban đêm/mưa: `[ ]`)*
  - Clip đã loại & lý do: `[VD: loại 2 clip do quay dọc / cầm tay rung...]`
- **Đánh giá Pre-label trên clip thử `c03`:**
  - Model thực chạy: `[VD: YOLOP + YOLO11n]` cho lớp `[...]`
  - Trên `[N]` track máy kiểm: Giữ `[ ]% ([ ])` · Sửa `[ ]% ([ ])` · Xoá `[ ]% ([ ])` · Bỏ sót thêm mới `[ ]` track · ID switch `[ ]`
  - Kết luận: `[Chốt dùng pre-label lớp nào / cảnh Việt Nam sai nhiều ở đâu]`

---

## Slide 2 · Quy trình & Phân vai *(Phụ trách: **E** · ~45″)*

- **Cấu trúc chia clip:** `2` overlap clip khó nhất (`c01` giao lộ có đèn, `c02` vạch mờ/che khuất) + `8` clip riêng (`c03`–`c10`).
- **Đổi vai giữa Round 1 và Round 2 (Task 6):**

| Thành viên | Round 1 (T0–T5) | Clip Round 1 | Round 2 (Task 6) |
| --- | --- | --- | --- |
| **A** (Đinh Hồng Hải) | Data lead + Annotator 1 | `c01, c02 (ann1)` + `c03, c04` | Reviewer (chốt `team-gold`, đo `iaa` v1) |
| **B** (Vũ Văn Đằng, 2A202603046) | Annotator 2 | `c01, c02 (ann2)` + `c05, c06` | Guideline owner (`QCD-25..27`, `decision.md`) |
| **C** | Annotator 3 | `c01, c02 (ann3)` + `c07, c08` | Annotator (sửa `ann3`, gom `qc2_sheet.csv`) |
| **D** | Reviewer | `c09` + kiểm chéo + `iaa` v0 | Annotator (sửa `ann1`, kiểm `≥30` nhãn QC2) |
| **E** (Bùi Thảo Linh) | Guideline owner | `c10` + `sources/guideline/slide` | Annotator (sửa `ann2`, kiểm `≥30` nhãn QC2) |

- **Kỷ luật quy trình:** Làm độc lập trên overlap clip; mọi sửa đổi guideline đều đi qua form (`cr_id`).

---

## Slide 3 · Đồng thuận `v0 → v1` *(Phụ trách: **D** · ~45″)*

- **Số liệu trung bình 3 cặp (`A–B`, `A–C`, `B–C`) trên `c01`, `c02`:**

| Chỉ số | `v0` (Round 1) | `v1` (Round 2) | Thay đổi | Mục tiêu đạt |
| --- | --- | --- | --- | --- |
| F1 chung / lớp thấp nhất | `[ ]` | `[ ]` | `[+...]` | `→ 1.0` (so `team-gold ≥ 0.85`) |
| Độ lệch vạch (px) | `[ ] px` | `[ ] px` | `[-... px]` | `≤ 5 px` |
| Cohen's kappa | `[ ]` | `[ ]` | `[+...]` | `≥ 0.8` |
| ID switch (tổng) | `[ ]` | `[ ]` | `[-...]` | Giảm về `0` |
| Flicker (tổng) | `[ ]` | `[ ]` | `[-...]` | Giảm về `0` |

- **Nhận xét nhanh:** `[Lớp/thuộc tính nào cải thiện rõ sau v1; điểm nào vẫn cần lưu ý]`

---

## Slide 4 · Hai Edge Case tiêu biểu & Form sửa Guideline *(Phụ trách: **C** · ~45″)*

- **Tổng hợp Task 5:** `[ ]` ca trong `edge_cases.csv` · `[ ]` form đã gửi (`CR-...`) · Kết quả duyệt: `[ ] Approve`, `[ ] Need info`, `[ ] Reject`.
- **Ca 1 (`[EC-01]` · Form `[CR-teamX-01]` · Trạng thái: `[Approve/...]`)**
  - Clip/frame: `[c01 f08–f14]` · Loại bất đồng: `[B/C]`
  - Khác biệt: `ann1` gán `[...]`, `ann2/ann3` gán `[...]`
  - Quy tắc đề xuất & xử lý: `[...]`
- **Ca 2 (`[EC-02]` · Form `[CR-teamX-02]` · Trạng thái: `[Approve/...]`)**
  - Clip/frame: `[c02 f05–f11]` · Loại bất đồng: `[B/C]`
  - Khác biệt: `[...]` → Quy tắc cập nhật: `[...]`
- *(Đính kèm 1–2 ảnh frame ĐÃ LÀM MỜ biển số, mặt người, che GPS)*

---

## Slide 5 · Quyết định bàn giao & Bài học *(Phụ trách: **B** — Vũ Văn Đằng · ~45″)*

- **Kết quả kiểm mẫu Phiếu QC 2 (`qc2_sheet.csv`):**
  - Tổng nhãn đã kiểm (clip riêng): `[Chờ đủ D+E >= 60]` nhãn (`≥ 60`) + so `team-gold` F1 = `[Chờ T6]`
  - Lỗi nặng: `[Chờ QC2]` · Lỗi chính: `[Chờ QC2]` (`[Chờ QC2]%`, ngưỡng `≤ 5%`) · Lỗi nhẹ: `[Chờ QC2]` · Lỗi dữ liệu (`QCD-25..27`): `0` lỗi nguồn thiếu trường / `0` `QCD-27` (cảnh báo `unique_videos=1`; `QCD-26` chờ D ký duyệt ảnh)
- **Quyết định cuối cùng:** **`[CHỜ T6: RELEASE / HOLD / REWORK]`**
  - Lý do theo quy tắc: `[Áp đúng thứ tự 1–5 khi đủ N>=60, số lỗi QC2, kết quả Form và chốt coach về unique_videos=1]`
  - Rủi ro còn lại: `10/10` clip cắt từ `1` video YouTube (`-dmbiBVPVZg`, `CC BY`), chưa có cảnh đêm/mưa; `10/10` clip có mặt/biển số cần che mờ (`QCD-26`); `[bổ sung tồn đọng v1/Form ở T6]`.
- **1 bài học lớn nhất của nhóm:** Đo thực tế sớm giúp phát hiện đúng nút thắt: pre-label `c03` chỉ giữ nguyên `13.3%` (`2/15`), xoá `66.7%` (`10/15`) và sót `100%` `lane`; ở overlap `v0`, `B–C` chỉ đạt `F1=0.291` (`c01`) và `0.500` (`c02`) vì `v0` chưa chốt rõ ranh giới `drivable` 2 chiều (`EC-03`). Nếu thu thập lại: thu thập đủ **10 video nguồn độc lập** (có thêm tối thiểu 1 cảnh đêm/mưa) thay vì cắt 10 đoạn từ 1 video.
