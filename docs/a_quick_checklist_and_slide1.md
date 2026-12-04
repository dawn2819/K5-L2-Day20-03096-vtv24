# Checklist hành động nhanh & Số liệu Slide 1 — Vai A (`vtv24`)

## 1. File đã sẵn sàng upload thẳng lên CVAT (`prelabel_out/`)

Upload vào từng Task CVAT: **Actions → Upload annotations → định dạng `CVAT 1.1`**.

| Thứ tự làm | Clip | Vai trò trong nhóm | File XML sẵn sàng upload | Số track pre-label | Điểm cần sửa nhanh trong CVAT (~3–4 phút/clip) |
| --- | --- | --- | --- | ---: | --- |
| **1 (Task 2)** | `c03` | Clip thử pre-label | `prelabel_out/vtv24_c03_prelabel.xml` | 15 (`drivable`: 1, `road_curb`: 1, `traffic_light`: 10, `traffic_sign`: 3) | Xoá hộp đếm ngược `#8` (nếu guideline không tính đèn đếm ngược); vẽ thêm biển cấm rẽ trái `f00` + vạch vàng tim đường; kéo thẳng đỉnh `drivable` qua xe máy. |
| **2 (Task 3 — ưu tiên 1)** | `c01` | Overlap 1 (`ann1`, ngồi tách B/C) | `prelabel_out/vtv24_c01_prelabel.xml` | 14 (`drivable`: 1, `road_curb`: 2, `traffic_light`: 3, `traffic_sign`: 8) | Kéo thẳng polygon `drivable` qua đuôi ô tô bạc (không khoét lỗ); lọc hộp biển báo trùng/nhiễu; vẽ thêm vạch làn trắng giữa đường. |
| **3 (Task 3 — ưu tiên 2)** | `c02` | Overlap 2 (`ann1`, ngồi tách B/C) | `prelabel_out/vtv24_c02_prelabel.xml` | 3 (`drivable`: 1, `road_curb`: 2) | Kéo thẳng đỉnh `drivable` qua xe máy phía trước; chỉnh `road_curb` mép trái/phải sát bó vỉa; kiểm tra biển báo nhỏ 2 bên phố. |
| **4 (Task 3 — clip riêng)** | `c04` | Clip riêng của A | `prelabel_out/vtv24_c04_prelabel.xml` | 3 (`drivable`: 1, `road_curb`: 1, `lane`: 1) | Kéo `drivable` & `road_curb` trái qua xe đạp; kéo dài `lane` L1 và vẽ thêm `lane` R1 (vạch trắng đứt bên phải). |

> **Nhớ quy tắc chống trừ điểm:**
> - Sau khi sửa xong từng clip, export định dạng **`CVAT for video 1.1`** thành `vtv24_c01_ann1.xml`, `vtv24_c02_ann1.xml`, `vtv24_c03_ann1.xml`, `vtv24_c04_ann1.xml`.
> - Ghi lại **≥ 2 chỗ cụ thể đã sửa pre-label** (clip + frame + track ID) và tuyệt đối **không trao đổi** với B, C về `c01`, `c02` trước Task 5.

---

## 2. Gợi ý 3 lỗi / bỏ sót tiêu biểu của Pre-label trên `c03` (gửi C/E cho Task 2)

1. **Bỏ sót biển báo Việt Nam (`missed`):** Biển cấm rẽ trái nền trắng viền đỏ bên phải giao lộ (`c03 f00–f04`) không được `yolo26s` (chỉ có COCO `stop sign`) và `yoloe-26s-seg` phát hiện ổn định.
2. **Bỏ sót vạch tim đường màu vàng (`missed`):** Vạch vàng mờ dưới bóng cây trên đường Hùng Vương (`c03 f00–f19`) bị bỏ sót do tương phản thấp dưới bóng râm.
3. **Nhầm hộp đồng hồ đếm ngược / khoét lỗ quanh xe máy (`delete` / `edit`):** `yolo26s` gộp/nhầm đèn đếm ngược (`track #8`) là một cụm `traffic_light` riêng; `sam2.1_b` khoét lõm vùng `drivable` quanh 3 xe máy đứng chờ đèn đỏ (cần kéo thẳng theo Road v2.0).

---

## 3. Khung số liệu chính xác cho Slide 1 (Dữ liệu & Pre-label — nói ~45 giây)

- **Dữ liệu (`QCD-25 = 0 lỗi`, `QCD-27 = 0 lỗi`):**
  - **10 clip × 20 frame = 200 frame**, độ phân giải chuẩn **1280×720**, **0 frame trùng MD5**.
  - Nguồn: **10/10 Creative Commons (`CC BY`)** (ghi chú minh bạch rủi ro: cắt từ 1 video gốc Hà Nội, 0 clip ban đêm/mưa).
  - Đủ **4 loại cảnh bắt buộc**: 2 giao lộ có đèn (`c01, c03`), 3 vạch rõ (`c04, c05, c10`), 2 hẻm–vạch mờ (`c02, c08`), 3 nhiều biển (`c06, c07, c09`). Overlap: `c01, c02`.
- **Pre-label (chạy offline trên GPU RTX 2050 — `c03` mất 12.95s; 4 clip của A mất 30.6s):**
  - Tổ hợp model cục bộ: `yolo26s.pt` (`traffic_light` + HSV color smoothing) + `yoloe-26s-seg.pt` (`traffic_sign`, `lane`) + `sam2.1_b.pt` (`drivable`, `road_curb`).
  - Sau khi sửa `c03`, chạy `code\prelabel_eval.py` để điền đúng 4 con số: **Giữ (`accept`) / Sửa (`edit`) / Xoá (`delete`) / Bỏ sót (`missed`)** và số **ID switch trước sửa** (không nói "khoảng"!).
  - **Chèn ảnh minh họa đã làm mờ biển số/mặt người** bằng `code\blur_privacy.py` (ví dụ `reports\evidence\c01_f00_blur.jpg`).
