# Kế hoạch Lab Day 20 – chia việc nhóm 5 người

- **Ngày:** 4 thg 12, 2026 (`@Someone`)
- **Nguồn:** Lab Ngày 20: Xưởng nhãn video Road/SVM (`09:30–13:00`, `210′`)
- **Lưu ý:** Điền tên thật vào 5 vai `A–E` trong [group.md](group.md) trước buổi học.

---

## 1. Phân vai

| Người | Vai round 1 | Vai round 2 (Task 6) | Clip được giao |
| --- | --- | --- | --- |
| **A** – người rành dòng lệnh | Data lead + Annotator 1 | Reviewer | Overlap `c01`, `c02` (bản `ann1`) + riêng `c03`, `c04` |
| **B** | Annotator 2 | Guideline owner | Overlap `c01`, `c02` (bản `ann2`) + riêng `c05`, `c06` |
| **C** | Annotator 3 | Annotator | Overlap `c01`, `c02` (bản `ann3`) + riêng `c07`, `c08` |
| **D** | Reviewer | Annotator | Riêng `c09` |
| **E** | Guideline owner | Annotator | Riêng `c10` |

- **Overlap clip (2 clip khó nhất):** `c01` = giao lộ có đèn, `c02` = vạch mờ hoặc bị xe máy che nhiều. Chỉ A, B, C gán (3 bản mỗi clip), ngồi tách nhau, không trao đổi đến Task 5. Đồng thuận tính theo từng cặp: `A–B`, `A–C`, `B–C`.
- **Clip thử pre-label ở Task 2:** `c03` (clip riêng có giao lộ).
- **Tổng:** A, B, C mỗi người ~80 frame (2 overlap + 2 riêng); D, E mỗi người 20 frame + việc review / guideline.

---

## 2. Chuẩn bị trước buổi (ai cũng làm)

- [ ] Mỗi người mang ≥ 2 video đúng quy cách (quay ngang, camera phía trước cố định, ≥ 720p, người quay không lái) hoặc ≥ 2 link Creative Commons, kèm ghi chú nguồn: ai quay, ngày, nơi quay / URL + giấy phép.
- [ ] Đăng nhập được CVAT và thư mục Drive của nhóm.
- [ ] Xem lại slide Day 11 và bài giảng Day 20.
- [ ] **A:** cài `ffmpeg` (+ `yt-dlp`), clone repo `K5-L23-Day20-SVM-Student`, chạy thử `make_clips` và `check_dataset`.
- [ ] **E:** tạo sẵn cây thư mục Drive (`raw/`, `frames/`, `cvat_export/`) và file mẫu: `sources.csv` (đủ cột mục 7), `edge_cases.csv`, `changelog.md`, khung guideline 1 trang, khuôn 5 slide.

---

## 3. Lịch và việc của từng người

| Giờ | Task | A | B | C | D | E |
| --- | --- | --- | --- | --- | --- | --- |
| **09:30–09:40** | **Kickoff** | Chốt vai, đưa video cho coach xem | như A | như A | như A | như A |
| **09:40–10:05** | **T0 Thu thập dữ liệu** | Gom `raw/v01..v10`, loại video hỏng; cắt 20 frame/clip (`ffmpeg` / `make_clips`); chạy `check_dataset`, tạo contact sheet | Chọn đoạn 4 s + `start_time`, gắn loại cảnh (đủ 4 loại bắt buộc), chọn 2 overlap clip | Tạo task CVAT: mỗi clip riêng 1 task; overlap 3 task mỗi clip (`c01_ann1..ann3`, `c02_ann1..ann3`) | Nếu thiếu video: tìm CC (tối đa 7′); kiểm giấy phép, loại clip quay khi lái; trả lời coach *"đã loại clip nào, vì sao"* | Điền `sources.csv` đủ cột, đặt tên file đúng mẫu, ghi note (chữ in hình, chói…) |
| **10:05–10:20** | **T1 Guideline v0** | Viết 5 quy tắc video (giữ ID, bị che, kết thúc / mở track, đổi thuộc tính); gán thử 1 frame | Liệt kê vùng không gán (chữ giờ/GPS, capo, kính bẩn); gán thử 1 frame | Gán thử frame khó nhất của overlap clip, tìm quy tắc có thể hiểu 2 cách | Xem contact sheet, chọn 4–5 lớp + lý do có số liệu | Viết guideline v0 1 trang, ghi edge-case log (≥ 3 dòng) |
| **10:20–10:35** | **T2 Pre-label** | Chạy model trên `c03` (gợi ý: YOLOP cho lane/drivable, YOLO-COCO cho đèn/biển; hỏng thì dùng bản dự phòng, ghi rõ) | Import vào CVAT, đếm track 1–5: giữ / sửa / xoá / bỏ sót (`prelabel_acceptance`) | Đếm ID switch trước khi sửa; ghi 3 chỗ model bỏ sót vào edge-case log | Đếm track 6–10: giữ / sửa / xoá / bỏ sót | Viết `prelabel_report.md` + 2 dòng lý do chốt pre-label |
| **10:35–11:05** | **T3 Round 1 (cá nhân)** | `c01`, `c02` (`ann1`) trước, rồi `c03`, `c04` | `c01`, `c02` (`ann2`) trước, rồi `c05`, `c06` | `c01`, `c02` (`ann3`) trước, rồi `c07`, `c08` | Gán `c09`, rồi kiểm chéo clip riêng của A, B, C (`check_tracks`, ghi mã QC) | Gán `c10`, gom file export, kiểm tên `teamX_cNN_annN.xml`, giữ edge-case log |
| **11:05–11:20** | **T4 Đồng thuận v0** | Cùng B, C chọn 3 chỗ đồng thuận thấp nhất | như A | như A | Chạy `iaa_video` trên `c01`, `c02` (3 cặp): F1, lệch vạch, kappa, ID switch, flicker | Điền tab *"Bảng đồng thuận"* của lớp, viết `iaa_report.md` (v0) |
| **11:20–11:30** | **Nghỉ** | — | — | — | — | — |
| **11:30–11:50** | **T5 Bất đồng + sửa guideline** | Giải thích cách mình gán; viết form 1 | Giải thích cách mình gán; viết form 2 | Giải thích cách mình gán; viết form 3 | Phân loại bất đồng A/B/C/D, viết `edge_cases.csv` (≥ 5 ca), làm mờ ảnh bằng chứng | Gửi form lên Google Form; khi coach duyệt thì cập nhật guideline v1 + changelog (mỗi dòng ghi mã form) |
| **11:50–12:10** | **T6 Round 2 + QC (đổi vai)** | *(Reviewer)* Chốt `team-gold` `c01`, `c02`; chạy `iaa_video` v1 | *(Guideline owner)* Kiểm `QCD-25…27` (`check_dataset`), chạy `gold_compare`, viết `decision.md` 5 dòng | *(Annotator)* Sửa bản `ann3` theo v1 (8′), rồi gom `qc2_sheet.csv` | *(Annotator)* Sửa bản `ann1` theo v1 (8′), rồi kiểm mẫu QC2 ≥ 30 nhãn | *(Annotator)* Sửa bản `ann2` theo v1 (8′), rồi kiểm mẫu QC2 ≥ 30 nhãn |
| **12:10–12:20** | **T7 Slide** | Slide 1: Dữ liệu & pre-label | Slide 5: Quyết định + bài học | Slide 4: Edge case & form | Slide 3: Đồng thuận v0 → v1 | Slide 2: Quy trình & phân vai; xuất `present.pdf` |
| **12:20–12:50** | **Present** | Mỗi người nói slide của mình (~45″). Nên xung phong (+4 điểm) | như A | như A | như A | như A |
| **12:50–13:00** | **Nộp bài** | Exit ticket + retro | Exit ticket + retro | Exit ticket + retro | Exit ticket + retro | Exit ticket + retro; kiểm đủ gói nộp |

---

## 4. Ai chịu trách nhiệm sản phẩm nào

| Sản phẩm | Chịu trách nhiệm | Hỗ trợ |
| --- | --- | --- |
| `frames/` (10 × 20), `contact_sheet.jpg` | A | B, C |
| `sources.csv` | E | D (kiểm giấy phép) |
| `guideline_v0.pdf`, `guideline_v1.pdf`, `changelog.md` | E | D |
| `prelabel_report.md` | E | A, B, C, D |
| `cvat_export/` (từng người + `team-gold`) | E gom, A chốt `team-gold` | Tất cả |
| `iaa_report.md` (v0 và v1) | D (v0), A (v1) | E |
| `edge_cases.csv` (≥ 5) + mã form (≥ 3) | D | A, B, C viết form |
| `qc2_sheet.csv`, `decision.md` | B | C, D, E |
| `present.pdf` | E | Tất cả |

---

## 5. Mốc kiểm và quy tắc nhóm

- **10:05:** phải có ≥ 8 clip hợp lệ (vẫn đủ 2 overlap clip). Dưới 8 clip thì phải dùng gói dự phòng và chỉ được tối đa 3/10 điểm thu thập.
- Clip chưa có dòng hợp lệ trong `sources.csv` thì chưa đưa vào CVAT.
- Sửa quy tắc chỉ qua form; sửa miệng bị −5.
- Mọi kết luận phải có số cụ thể (không "khoảng", "chắc là"); mỗi lần thiếu bị −5.
- A, B, C mỗi người ghi ≥ 2 chỗ đã sửa pre-label. `F1 > 0,95` là dấu hiệu bất thường (giữ nguyên pre-label hoặc nhìn bài nhau).
- T3 trễ quá 5′: bớt clip riêng (bỏ `c04`, `c06`, `c08` trước). Không bao giờ bớt overlap clip, T4, T5.
- Mọi ảnh đưa ra slide / form / Sheet chung: làm mờ biển số, mặt người, che GPS (D kiểm trước khi gửi).

---

## 6. Quy tắc quyết định (B áp ở Task 6)

1. Mẫu dưới 60 nhãn → kiểm thêm cho đủ.
2. ≥ 1 lỗi nặng → **Rework** (riêng `QCD-25` do thiếu thông tin nguồn → **Hold**).
3. Lỗi chính > 5% số nhãn đã kiểm → **Rework**.
4. Còn ca chờ coach duyệt → **Hold**.
5. Còn lại → **Release**.
