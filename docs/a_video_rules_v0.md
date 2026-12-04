# Phần đóng góp Guideline v0 — Vai A (5 quy tắc video + lựa chọn 5 lớp chính)

- **Nhóm:** `vtv24` · **Người soạn:** A — Đinh Hồng Hải (03096)
- **Dùng cho:** Gửi vai E ghép vào `guideline_v0.pdf` (Task 1) và làm chuẩn chung cho cấu hình CVAT (`configs/road_v2_video_labels.json`).

---

## 1. 5 lớp nhãn chính được chọn (theo Road v2.0)

| # | Lớp | Dạng hình | Thuộc tính bắt buộc (`*` = mutable theo frame) | Lý do chọn (có số liệu trên 10 clip) |
| --- | --- | --- | --- | --- |
| 1 | `drivable` | `polygon` | `area_type` (`direct`, `alternative`) | Có mặt ở **10/10 clip**, bao gồm 2 clip hẻm/vạch mờ (`c02, c08`). |
| 2 | `lane` | `polyline` | `position*`, `style*`, `color`, `kind` | Có mặt rõ ở **8/10 clip** (`c01, c03–c06, c09, c10`) và bị xe máy che/mờ ở `c02, c08`. |
| 3 | `road_curb` | `polyline` | *(không có)* | Có mặt ở **10/10 clip** (bó vỉa đỏ-trắng/vàng-đen ở `c04, c06, c10` và mép hẻm `c02, c08`). |
| 4 | `traffic_light` | `rectangle` | `color*`, `type`, `facing`, `edge_zone` | Có mặt ở **3/10 clip** giao lộ (`c01, c03, c05`), cốt lõi để đo `kappa` và `flicker` trên overlap `c01`. |
| 5 | `traffic_sign` | `rectangle` | `group`, `facing`, `edge_zone` | Có mặt ở **7/10 clip**, trong đó 3 clip `nhiều biển` (`c06, c07, c09`). |

> Không gán xe máy, ô tô, xe buýt, người đi bộ, xe đạp. Khi các vật này che phần tử đường, bật cờ `occluded` của phần tử đường đó.

---

## 2. 5 quy tắc bắt buộc cho gán nhãn video (Track & Thời gian)

1. **Giữ ID xuyên suốt clip (`QCV-21`):** Mỗi phần tử đường (1 vạch làn, 1 cụm đèn, 1 tấm biển, 1 vùng `drivable` cùng `area_type`) giữ **duy nhất 1 track ID** từ lúc xuất hiện đến khi rời khung hình. Không gộp hai vật khác nhau vào chung một ID.
2. **Xử lý khi bị xe máy/ô tô che khuất (`occluded`, `QCV-24`):**
   - Nếu vật bị che **≤ 5 frame liên tiếp** (≤ 1 giây) và chắc chắn là cùng vật cũ khi hiện lại → **giữ nguyên ID cũ**, nối polyline qua chỗ che và bật `occluded=1` tại các frame bị che.
   - Nếu bị che **> 5 frame** hoặc không chắc chắn cùng một vạch/biển → kết thúc track cũ (`outside=1`), mở track mới khi xuất hiện lại và ghi vào `edge_cases.csv`.
3. **Mở và đóng vòng đời track (`QCV-24`, `QC1-08/10`):**
   - Mở track tại frame đầu tiên vật đạt chiều cao **≥ 8 px** (với `traffic_light`, `traffic_sign`) hoặc nhìn thấy rõ nét phần tử đường (`lane`, `road_curb`, `drivable`).
   - Đóng track bằng cờ **`outside=1`** đúng tại frame đầu tiên vật hoàn toàn rời khỏi khung hình (không để khung/đường kẹt lại ở mép ảnh).
4. **Đổi thuộc tính theo thời gian (`QCV-22`, chống flicker):**
   - Chỉ đổi `traffic_light.color` (hoặc `lane.style` khi vạch đứt chuyển sang vạch liền) tại **đúng frame trạng thái ngoài thực tế thay đổi**.
   - Cấm để thuộc tính nhảy qua lại giữa hai frame liên tiếp (ví dụ `green → unknown → green`). Nếu đèn bị che tạm thời, giữ nguyên màu đang sáng trước khi che và bật `occluded=1`.
5. **Hình học ổn định & Keyframe (`QCV-23`, `QC1-04`):**
   - Mọi `lane` và `road_curb` polyline vẽ **từ gần xe (đáy ảnh) ra xa (phía trên)**, đặt đúng tâm vệt sơn (sai lệch ≤ 5 px), không kéo vượt điểm còn nhìn thấy.
   - Chỉnh nhãn ở các **keyframe** (mặc định cách 4 frame + frame đầu/cuối) rồi để CVAT nội suy; chỉ thêm keyframe khi đường/hộp lệch > 5 px hoặc dịch chuyển giật > 10 px giữa 2 frame liên tiếp.

---

## 3. Vùng không gán (phối hợp với vai B)

- Không gán nắp capo, tay lái/gương, vết bẩn kính, chữ ngày giờ/GPS (nếu có), hình phản chiếu trên kính/thùng xe, biển báo in trên thân xe buýt/tải, vùng đỗ xe máy sát lề (không tính vào `drivable` `direct`).
- **Quyền riêng tư (`QCD-26`):** Mọi ảnh chụp đưa ra Google Form, Slide, Edge Case Registry phải chạy `code/blur_privacy.py` làm mờ biển số và mặt người trước khi gửi.
