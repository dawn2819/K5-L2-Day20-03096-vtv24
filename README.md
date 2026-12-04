# Lab Day 20 – Xưởng nhãn video Road/SVM (`K5-L2-Day20-03096-vtv24`)

- **Thời gian:** 09:30–13:00 (210′), ngày 04/12/2026
- **Quy mô:** Nhóm 5 người (vai `A`–`E`)
- **Tài liệu chính:**
  - [group.md](docs/planning/group.md) — Thông tin thành viên, phân vai A–E, quy ước overlap/pre-label
  - [phan_cong.md](docs/planning/phan_cong.md) — Kế hoạch chi tiết, lịch trình 09:30–13:00 (Kickoff → T7 → Present → Nộp bài) và bảng sản phẩm

> [!IMPORTANT]
> Điền tên thật của 5 thành viên vào các vai **A–E** trong [group.md](docs/planning/group.md) trước buổi học.

---

## Chuẩn bị trước buổi (ai cũng làm)

- [ ] Mỗi người mang **≥ 2 video đúng quy cách** (quay ngang, camera phía trước cố định, `≥ 720p`, người quay không lái) hoặc **≥ 2 link Creative Commons**, kèm ghi chú nguồn: ai quay, ngày, nơi quay / URL + giấy phép.
- [ ] Đăng nhập được **CVAT** và **thư mục Drive** của nhóm.
- [ ] Xem lại slide **Day 11** và bài giảng **Day 20**.
- [ ] **Vai A:** cài `ffmpeg` (+ `yt-dlp`), clone repo `K5-L23-Day20-SVM-Student`, chạy thử `make_clips` và `check_dataset`.
- [ ] **Vai E:** tạo sẵn cây thư mục Drive (`raw/`, `frames/`, `cvat_export/`) và file mẫu: `sources.csv` (đủ cột mục 7), `edge_cases.csv`, `changelog.md`, khung guideline 1 trang, khuôn 5 slide.

---

## Cấu trúc repo (sau khi dọn)

```text
./                        # Sản phẩm nộp (mục 7 đề lab)
├── sources.csv  guideline_v0.pdf  guideline_v1.pdf  changelog.md
├── prelabel_report.md  iaa_report.md  edge_cases.csv  qc2_sheet.csv  decision.md
├── cvat_labels.json      # Bộ nhãn CVAT dùng chung
├── cvat_export/
│   ├── v0/  v1/          # Nhãn Round 1 / Round 2 của từng người
│   ├── team-gold/        # Gold c01, c02 (Reviewer chốt)
│   └── prelabel/         # Pre-label của máy (A, B, D) và bản B sửa c03
├── code/                 # Công cụ kiểm: check_dataset, check_tracks, qc2_summary, make_contact_sheet
│   ├── prelabel/         # Chạy và tinh chỉnh pre-label (Task 2)
│   ├── cvat_setup/       # Tạo task và nhập XML vào CVAT
│   └── round2/           # Script sửa theo handoff Round 2
├── docs/
│   ├── guideline/        # Bản nguồn md/html của guideline v0, v1 và khuôn
│   ├── planning/         # Phân công, kế hoạch và chuẩn bị của từng vai
│   └── review/           # Review Round 1 và handoff của Reviewer D
├── reports/              # Báo cáo phụ (QCD, pre-label c09) và ảnh bằng chứng đã làm mờ
├── present/              # Khuôn 5 slide (xuất present.pdf từ đây)
├── frames/  raw/         # Chỉ giữ .gitkeep; ảnh và video không đưa lên GitHub
```

## Cấu trúc thư mục Drive & sản phẩm nhóm

```text
Drive nhóm/
├── raw/                  # Video gốc v01..v10
├── frames/               # 10 clip × 20 frame + contact_sheet.jpg
├── cvat_export/          # File export từng người (teamX_cNN_annN.xml) + team-gold
├── sources.csv           # Nguồn & giấy phép clip
├── guideline_v0.pdf
├── guideline_v1.pdf
├── changelog.md
├── prelabel_report.md
├── iaa_report.md         # v0 và v1
├── edge_cases.csv        # ≥ 5 ca + mã form (≥ 3)
├── qc2_sheet.csv
├── decision.md
└── present.pdf
```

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

## Mốc kiểm và quy tắc nhóm

- **10:05:** phải có **≥ 8 clip hợp lệ** (vẫn đủ 2 overlap clip). Dưới 8 clip thì phải dùng gói dự phòng và chỉ được tối đa **3/10 điểm** thu thập.
- Clip chưa có dòng hợp lệ trong `sources.csv` thì **chưa đưa vào CVAT**.
- Sửa quy tắc **chỉ qua form**; sửa miệng bị **−5**.
- Mọi kết luận phải có **số cụ thể** (không "khoảng", "chắc là"); mỗi lần thiếu bị **−5**.
- A, B, C mỗi người ghi **≥ 2 chỗ đã sửa pre-label**. `F1 > 0,95` là dấu hiệu bất thường (giữ nguyên pre-label hoặc nhìn bài nhau).
- **T3 trễ quá 5′:** bớt clip riêng (bỏ `c04`, `c06`, `c08` trước). Không bao giờ bớt overlap clip, T4, T5.
- Mọi ảnh đưa ra slide / form / Sheet chung: **làm mờ biển số, mặt người, che GPS** (D kiểm trước khi gửi).

---

## Quy tắc quyết định (B áp ở Task 6)

1. Mẫu dưới 60 nhãn → kiểm thêm cho đủ.
2. ≥ 1 lỗi nặng → **Rework** (riêng `QCD-25` do thiếu thông tin nguồn → **Hold**).
3. Lỗi chính > 5% số nhãn đã kiểm → **Rework**.
4. Còn ca chờ coach duyệt → **Hold**.
5. Còn lại → **Release**.
