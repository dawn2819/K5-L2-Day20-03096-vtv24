# Báo cáo kiểm tra dữ liệu cấp lô (`QCD-25..27` — Người B, Task 6)

- **Phụ trách kiểm:** Vai B — **Vũ Văn Đằng (`2A202603046`)** *(Guideline owner vòng 2)*
- **Nhóm / Tiền tố:** `vtv24` (`teamA`) · **Ngày:** `04/12/2026`
- **Phạm vi kiểm:** `sources.csv` (`10` dòng) + `frames/c01..c10` (`200` ảnh JPG) + ảnh bằng chứng T5/T7.

---

## 1. Tổng hợp `QCD-25`, `QCD-26`, `QCD-27`

| Mã QC | Mức độ | Phạm vi B đã kiểm | Kết quả thực tế | Ghi nhận & hành động cho `decision.md` |
| --- | --- | --- | --- | --- |
| **`QCD-25`** | **nặng** | Toàn bộ `10` dòng trong [sources.csv](../sources.csv) (`source_type`, `url_or_owner`, `licence_or_consent`, `recorded_date`, `location`, `start_time`, `scene`, `conditions`, `overlap`) | Đủ `10/10` dòng thông tin nguồn & giấy phép `CC BY` (kênh *Vietnam Silent Routes*, URL `-dmbiBVPVZg`, upload `2024-12-05`). Phân bố `4` cảnh đều `≥ 2` (`giao lộ có đèn: 2`, `hẻm/vạch mờ: 2`, `vạch rõ: 3`, `nhiều biển: 3`); `overlap: c01, c02`. | **0 dòng thiếu thông tin nguồn**; có **1 cảnh báo quy tắc (`unique_videos=1`)** do cả `10` đoạn trích từ `1` video YouTube ở các mốc thời gian khác nhau → cần ghi rõ vào mục *Quyết định / Rủi ro còn lại* theo phản hồi của coach. |
| **`QCD-26`** | **chính** | Rà trực quan `f00` trên cả `10` clip (`c01–c10`) + quét `yolov8n.onnx` (`conf ≥ 0.25`) tại `f00, f09, f19` + tạo & soi trực tiếp `2` ảnh bằng chứng Form #2 | **0/10** clip có chữ ngày/giờ, tốc độ hay tọa độ GPS gắn đè; nhưng **10/10** clip gốc đều có biển số xe hoặc mặt người (cần che mờ trước khi đưa lên Form/Slide/Sheet). Đã tạo và tự kiểm tra bằng mắt `2` ảnh đã che mờ cho Form #2 ([c02](../reports/evidence/form2_b_c02_f00_blur.jpg), [c01](../reports/evidence/form2_b_c01_f00_blur.jpg)) — không còn lộ mặt/biển số đọc được. | Trước khi nộp Form và xuất `present.pdf`, **cùng D ký xác nhận `privacy_checked=yes`** cho mọi ảnh đưa ra ngoài (đặc biệt lưu ý xe ô tô/xe máy rõ biển ở `c01`, `c02`, `c04`, `c08`, `c10`). |
| **`QCD-27`** | **nhẹ** | Chạy `python code/check_dataset.py` trên toàn bộ `frames/` | `10` clip × `20` JPG = `200` ảnh `1280×720` ngang, đúng tên `teamA_cNN_001..020.jpg`, đủ thứ tự `001–020`, `200/200` SHA-256 duy nhất. | **0 lỗi `QCD-27`**. |

---

## 2. Chi tiết kiểm `QCD-26` theo từng clip (`yolov8n.onnx`, `f00 / f09 / f19`)

*(Quét tự động đối tượng cần che mờ trước khi trích ảnh minh họa lên Form / Slide / Sheet chung; góc ảnh sạch hoàn toàn overlay GPS/ngày giờ.)*

| Clip | Cảnh | `person` (`f00 / f09 / f19`) | `car+moto+bus+truck` (`f00 / f09 / f19`) | Lưu ý trực quan `QCD-26` nếu trích ảnh minh họa |
| --- | --- | --- | --- | --- |
| `c01` | Giao lộ có đèn (`overlap`) | `8 / 5 / 4` | `6 / 7 / 5` | Biển số KIA bạc ở giữa & xe máy 2 bên rất rõ → **bắt buộc làm mờ** (đã có mẫu `form2_b_c01_f00_blur.jpg`). |
| `c02` | Hẻm–vạch mờ (`overlap`) | `5 / 4 / 4` | `2 / 5 / 3` | Mặt người bên trái + biển số xe máy giữa/phải → **bắt buộc làm mờ** (đã có mẫu `form2_b_c02_f00_blur.jpg`). |
| `c03` | Giao lộ có đèn | `1 / 5 / 4` | `6 / 7 / 7` | Xe máy đứng chờ đèn ở giữa đường + không có chữ GPS. |
| `c04` | Vạch rõ | `3 / 3 / 2` | `8 / 5 / 7` | Nhiều ô tô đỗ lề phải & người đi xe đạp bên trái. |
| `c05` | Vạch rõ | `3 / 4 / 3` | `8 / 4 / 4` | Xe tải xanh bên phải & ô tô ngược/cùng chiều. |
| `c06` | Nhiều biển | `3 / 3 / 5` | `9 / 10 / 7` | Người đi xe máy bên phải & nhiều ô tô/xe tải làn giữa. |
| `c07` | Nhiều biển | `1 / 2 / 3` | `7 / 9 / 7` | Biển số & chữ thân xe buýt ở giữa khung → **bắt buộc làm mờ** nếu đưa lên slide. |
| `c08` | Hẻm–vạch mờ | `1 / 5 / 4` | `7 / 2 / 6` | Xe ô tô trắng đỗ bên trái lộ biển số trước rất nét ở `f00` + dãy xe máy bên phải. |
| `c09` | Nhiều biển | `2 / 3 / 4` | `4 / 6 / 5` | Người đi bộ & xe ô tô/xe máy phía trước. |
| `c10` | Vạch rõ | `2 / 1 / 2` | `5 / 4 / 9` | Đầu xe tải trắng sát mép phải & xe làn giữa. |

---

## 3. Hiện trạng kiểm tra XML Round 1 (`python code/check_tracks.py`) trước khi sang v1

- **Đạt 0 lỗi `QCV-21..24` (`5/9` XML hiện có):** `teamA_c01_ann2.xml`, `teamA_c02_ann2.xml`, `teamA_c05_ann2.xml`, `teamA_c06_ann2.xml` (B), `teamA_c02_ann3.xml` (C).
- **Cảnh báo `QCV-23` còn tồn tại ở v0 (`4/9` XML):** `teamA_c01_ann3.xml` (`2` dòng), `teamA_c07.xml` (`16` dòng), `teamA_c08.xml` (`8` dòng) của C và `teamA_c10_ann5.xml` (`1` dòng trên `traffic_sign` track 6 `f05`) của E — chuyển sang Round 2 (`cvat_export/v1/`) xử lý mượt cùng các ca Form được duyệt.
