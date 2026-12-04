# Guideline v0 – Road/SVM (nhóm `vtv24` / `teamA`)

- **Phiên bản:** `v0` (Baseline · Round 1) · **Ngày:** `04/12/2026` · **Phụ trách v0:** Vai E — Bùi Thảo Linh (`2A202603093`) (tổng hợp đóng góp A, B, C, D)
- **Dữ liệu áp dụng:** `10` clip `c01–c10` (`200` frame, `1280×720`, `sources.csv`). Mọi thay đổi sau bản này **chỉ qua Google Form** (`cr_id`) và ghi vào `changelog.md`.

---

## 1. Năm lớp nhãn chính được chọn & Lý do có số liệu (Road v2.0 · `cvat_labels.json`)

**Không gán** xe máy, ô tô, xe tải, xe buýt, người đi bộ, người đi xe đạp. Khi các vật này che một phần tử đường, giữ nguyên nhãn phần tử đường đó và bật cờ **`occluded`** của CVAT.

| # | Lớp chọn | Cách vẽ | Thuộc tính bắt buộc (`cvat_labels.json`) | Lý do chọn có số liệu từ `contact_sheet.jpg` (`10` clip) |
| --- | --- | --- | --- | --- |
| 1 | `drivable` | `polygon` | *(cờ `occluded` của CVAT)* | Có mặt ở **10/10 clip**, gồm `2` clip hẻm/vạch mờ (`c02, c08`). |
| 2 | `lane` | `polyline` | `type`: `lien` / `dut` · `color`: `trang` / `vang` | Rõ nét ở **8/10 clip** (`c01, c03–c06, c09, c10`); mờ/xe che ở `c02, c08`. |
| 3 | `road_curb` | `polyline` | *(cờ `occluded` của CVAT)* | Có mặt ở **10/10 clip** (bó vỉa đỏ-trắng/vàng-đen hoặc mép hẻm). |
| 4 | `traffic_light` | `rectangle` | `color*`: `do` / `vang` / `xanh` / `tat` / `khong_ro` | Có mặt ở **3/10 clip** giao lộ (`c01, c03, c05`), lõi đo `kappa` & `flicker` ở `c01`. |
| 5 | `traffic_sign` | `rectangle` | `group`: `cam` / `nguy_hiem` / `hieu_lenh` / `chi_dan` / `phu` | Có mặt ở **7/10 clip**, gồm `3` clip nhiều biển (`c06, c07, c09`). |

*(Các lớp `crosswalk`, `stop_line`, `road_arrow`, `road_text` trong `cvat_labels.json` có thể gán bổ sung khi xuất hiện rõ nét; thống nhất xuất giá trị thuộc tính theo `cvat_labels.json` để khớp script đo đồng thuận `iaa_video`.)*

---

## 2. Năm quy tắc bắt buộc cho video (Track & Thời gian — A đề xuất, nhóm thống nhất)

1. **Giữ ID xuyên suốt clip (`QCV-21`):** Mỗi phần tử đường (1 vạch làn, 1 cụm đèn, 1 biển báo, 1 vùng `drivable`) giữ **duy nhất 1 track ID** từ lúc xuất hiện đến khi rời khung hình; không gộp 2 vật vào 1 ID.
2. **Xử lý khi bị xe che khuất (`occluded`, `QCV-24`):** Bị che **≤ 5 frame liên tiếp** (≤ 1 giây) và chắc chắn là cùng vật cũ → **giữ nguyên ID cũ**, nối hình qua chỗ che và bật `occluded=1`. Bị che **> 5 frame** hoặc không chắc → đóng track cũ (`outside=1`), mở track mới và ghi `edge_cases.csv`.
3. **Mở và đóng vòng đời track (`QCV-24`):** Mở track khi biển/đèn đạt chiều cao **≥ 8 px** hoặc phần tử đường nhìn rõ; đóng track bằng cờ **`outside=1`** đúng tại frame đầu tiên vật rời hẳn khung hình.
4. **Đổi thuộc tính theo thời gian (`QCV-22`):** Chỉ đổi `traffic_light.color` (hoặc thuộc tính khác) tại **đúng frame trạng thái thực tế thay đổi**; không để thuộc tính nhảy qua lại giữa 2 frame liền nhau (flicker). Nếu đèn bị che tạm thời, giữ nguyên màu và bật `occluded=1`.
5. **Hình học ổn định & Keyframe (`QCV-23`):** Vẽ `lane` và `road_curb` từ gần xe (đáy ảnh) ra xa (trên), bám tâm vệt (≤ 5 px). Chỉnh ở **keyframe**, để CVAT nội suy phần giữa và kiểm đủ 20 frame tránh giật > 10 px.

---

## 3. Vùng không gán & Quyền riêng tư (`QCD-26`)

- **Vùng không gán:** Chữ ngày/giờ, tốc độ, GPS in trên hình · nắp capo, tay lái/gương · vết bẩn hoặc phản chiếu trên kính · biển báo in trên thân xe buýt/xe tải · các phương tiện và người tham gia giao thông.
- **Quyền riêng tư (`QCD-26`):** Mọi ảnh đưa ra Google Form, Sheet chung hoặc Slide thuyết trình phải làm mờ biển số xe, mặt người và che GPS (D kiểm trước khi gửi).

---

## 4. Ca còn chưa rõ (đưa vào `edge_cases.csv` xử lý qua Form ở Task 5)

- Biển / đèn ở xa nhỏ dưới bao nhiêu px thì không gán (ví dụ `c10` có đèn ngã tư xa `~3–5 px`)?
- Vạch đứt (`type=dut`) bị bóng cây ngắt quãng: gộp cả tuyến 1 track hay tách từng vạch (`c02, c10`)?
- `drivable` khi có xe đỗ sát lề (`c02` xe máy, `c10` SUV trắng) có tính phần dưới xe đỗ và bật `occluded=1` không?
- Đồng hồ đếm ngược gắn cạnh đèn giao lộ (`c01, c03`) và biển tên ngõ không thuộc QCVN 41 (`c10`) có gán không?
