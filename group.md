# Thông tin nhóm – Lab Day 20 (5 người)

- **Chủ đề:** Lab Ngày 20 – Xưởng nhãn video Road/SVM (`09:30–13:00`, `210′`)
- **Ngày:** 04/12/2026
- **Lưu ý:** Điền tên thật vào 5 vai `A–E` trước buổi học.

## Thông tin chung

| Mục | Giá trị |
| --- | --- |
| Mã nhóm (`teamX`) | `vtv24` *(tiền tố file ảnh/XML hiện dùng: `teamA`)* |
| Link Drive nhóm | `[Điền link Google Drive]` |
| Link CVAT / Project | `http://localhost:8080/projects/10` *(CVAT local)* / `[Link CVAT lớp]` |
| Repo thực hành | `K5-L23-Day20-SVM-Student` |

---

## Thành viên và phân vai

| Vai | Họ và tên | Ghi chú vai trò | Vai Round 1 (T0–T5) | Vai Round 2 (Task 6) | Clip được giao | Slide phụ trách (T7) |
| --- | --- | --- | --- | --- | --- | --- |
| **A** | Đinh Hồng Hải (03096) | Người rành dòng lệnh | Data lead + Annotator 1 | Reviewer | Overlap `c01`, `c02` (bản `ann1`) + riêng `c03`, `c04` | Slide 1: Dữ liệu & pre-label |
| **B** | Vũ Văn Đằng (2A202603046) | Thành viên | Annotator 2 | Guideline owner | Overlap `c01`, `c02` (bản `ann2`) + riêng `c05`, `c06` | Slide 5: Quyết định + bài học |
| **C** | `[Điền tên thật]` | Thành viên | Annotator 3 | Annotator | Overlap `c01`, `c02` (bản `ann3`) + riêng `c07`, `c08` | Slide 4: Edge case & form |
| **D** | `[Điền tên thật]` | Thành viên | Reviewer | Annotator | Riêng `c09` | Slide 3: Đồng thuận v0 → v1 |
| **E** | Bùi Thảo Linh (2A202603093) | Thành viên | Guideline owner | Annotator | Riêng `c10` | Slide 2: Quy trình & phân vai; xuất `present.pdf` |

---

## Quy ước chia clip & làm việc độc lập

- **Overlap clip (2 clip khó nhất):**
  - `c01` = giao lộ có đèn.
  - `c02` = vạch mờ hoặc bị xe máy che nhiều.
  - Chỉ **A, B, C** gán (3 bản mỗi clip: `c01_ann1..ann3`, `c02_ann1..ann3`), **ngồi tách nhau, không trao đổi đến Task 5**.
  - Đồng thuận tính theo từng cặp: `A–B`, `A–C`, `B–C`.
- **Clip thử pre-label ở Task 2:** `c03` (clip riêng có giao lộ).
- **Tổng khối lượng frame:**
  - **A, B, C:** mỗi người ~80 frame (2 overlap + 2 riêng).
  - **D, E:** mỗi người 20 frame + việc review / guideline.
- **Quy ước đặt tên file export CVAT:** `teamX_cNN_annN.xml`.

---

## Phân công sở hữu sản phẩm chính

- **A:** `frames/` (`10 × 20`), `contact_sheet.jpg`, chốt `team-gold` (`cvat_export/`), `iaa_report.md` (v1).
- **B:** `qc2_sheet.csv`, `decision.md`.
- **C:** hỗ trợ `frames/`, `contact_sheet.jpg`, gom `qc2_sheet.csv`, viết form sửa guideline.
- **D:** `iaa_report.md` (v0), `edge_cases.csv` (≥ 5 ca) + kiểm làm mờ biển số/mặt người/GPS trước khi gửi, hỗ trợ kiểm giấy phép `sources.csv` và review chéo Round 1.
- **E:** `sources.csv`, `guideline_v0.pdf`, `guideline_v1.pdf`, `changelog.md`, `prelabel_report.md`, gom `cvat_export/`, `present.pdf`, kiểm đủ gói nộp cuối buổi.
