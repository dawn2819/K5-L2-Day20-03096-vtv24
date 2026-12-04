# Báo cáo đánh giá Pre-label (`prelabel_report.md`)

- **Nhóm:** `vtv24` (`teamA`)
- **Clip thử (Task 2 · 10:20–10:35):** `c03` (Hùng Vương, Hà Nội — `20` frame, `1280×720`, giao lộ có đèn)
- **Phụ trách tổng hợp:** Vai E (nhận model & bản XML pre-label `prelabel_out/vtv24_c03_prelabel.xml` trên nhánh `origin/feat/role-a-prelabel-and-code` từ vai A — Đinh Hồng Hải; đang chờ bản sửa tay `c03` + bảng đếm của B [track 1–5] và D [track 6–10])

---

## 1. Model thực chạy & phạm vi áp dụng

| Lớp nhãn (Road v2.0) | Model thực chạy (offline · RTX 2050) | Thời gian `c03` | Ghi chú kỹ thuật & sai khác schema |
| --- | --- | --- | --- |
| `traffic_light` | `yolo26s.pt` (+ HSV color smoothing) | gộp `12.95s` | Chỉ phát hiện theo COCO; có gộp nhầm đồng hồ đếm ngược (`track #8`). |
| `traffic_sign`, `lane` | `yoloe-26s-seg.pt` | gộp `12.95s` | Trên `c03`, `lane` ra **0 track**; `traffic_sign` ra 3 track (`group` dạng tiếng Anh `information`/`other`). |
| `drivable`, `road_curb` | `sam2.1_b.pt` | gộp `12.95s` | `drivable` tự khoét lõm quanh 3 xe máy đứng chờ đèn đỏ; `road_curb` mới bắt 1 đoạn `f12..f19`. |

> **Lưu ý đồng bộ schema trước khi chạy `prelabel_eval.py` / `iaa_video.py`:** `vtv24_c03_prelabel.xml` đang xuất thuộc tính tiếng Anh theo `configs/road_v2_video_labels.json` (`color=red`, `group=information`), trong khi các task trên CVAT local (`cvat_labels.json`) dùng giá trị tiếng Việt (`do`, `chi_dan`, `dut`, `trang`). Cần quy đổi hoặc thống nhất 1 bảng nhãn trước khi chấm tự động.

---

## 2. Kiểm kê `15` track máy sinh ra trên `c03` & kết quả kiểm tra (`B`, `C`, `D`)

*(Nguồn: `prelabel_out/vtv24_c03_prelabel.xml` trên nhánh `origin/feat/role-a-prelabel-and-code`)*

- **Tổng số track máy sinh trên `c03`:** **`15` track** (`1` `drivable`, `1` `road_curb`, `10` `traffic_light`, `3` `traffic_sign`, `0` `lane`).
- **Danh sách track máy cụ thể:**
  - `drivable`: `id=0` (`f00..f19`)
  - `road_curb`: `id=1` (`f12..f19`)
  - `traffic_light`: `id=2, 3` (`f00..f19`), `id=4` (`f00..f08`), `id=5` (`f00..f05`), `id=6` (`f01..f09`), `id=7, 8` (`f04..f19`), `id=10, 11` (`f09..f15`), `id=13` (`f15..f18`)
  - `traffic_sign`: `id=15` (`f00..f07`), `id=17` (`f05..f19`), `id=19` (`f07..f19`)
- **Mẫu số track máy đã kiểm (giữ + sửa + xoá):** `[Chờ B đếm track 1–5 và D đếm track 6–10 sau khi nhập & sửa c03]`
- **Số lần ID switch trước khi sửa (C đếm qua 20 frame):** `[Chờ C đếm trên CVAT / chạy code/prelabel_eval.py khi có bản c03 đã sửa]`

| Hạng mục | Số track | Tỉ lệ trên mẫu số đã kiểm (`N = ...`) | Ghi chú thực tế từ bản gốc |
| --- | --- | --- | --- |
| **Giữ (`accept`)** | `[Chờ B/D]` | `[ ]%` | Đúng hoàn toàn hình học & thuộc tính |
| **Sửa (`edit`)** | `[Chờ B/D]` | `[ ]%` | Vd: `id=0` (`drivable` khoét lỗ quanh xe máy), `id=1` (`road_curb` thiếu `f00..f11`) |
| **Xoá (`delete`)** | `[Chờ B/D]` | `[ ]%` | Vd: `id=8` (đồng hồ đếm ngược bị nhận nhầm là `traffic_light`) / các cụm đèn đứt đoạn |
| **Bỏ sót (`missed`)** | `[Chờ B/D]` | *(tính riêng — track người vẽ thêm)* | Model không bắt được `lane` (`0` track) và biển báo Việt Nam bên phải (`f00–f04`) |

---

## 3. Ba dẫn chứng model bỏ sót / sai tiêu biểu trên `c03` (đã ghi vào `edge_cases.csv`)

1. **Vị trí 1 (`c03`, `f00–f04`, lớp `traffic_sign` — `EC-05`):** Biển **cấm rẽ trái** nền trắng viền đỏ bên phải giao lộ không được `yolo26s` (COCO) và `yoloe-26s-seg` phát hiện ổn định (`0` track đúng cho biển này).
2. **Vị trí 2 (`c03`, `f00–f19`, lớp `lane` — `EC-06`):** **Vạch vàng tim đường** (vạch vàng kép dưới bóng cây đường Hùng Vương) bị bỏ sót hoàn toàn (`0` track `lane` trong toàn bộ `vtv24_c03_prelabel.xml`) do tương phản thấp dưới bóng râm.
3. **Vị trí 3 (`c03`, `f04–f19` & `f00–f19`, lớp `traffic_light` & `drivable` — `EC-07`):** `yolo26s` nhận nhầm **đồng hồ đếm ngược (`track #8`)** thành một `traffic_light` riêng (cần `delete`), đồng thời `sam2.1_b` **khoét lõm vùng `drivable` (`track #0`)** quanh 3 xe máy đứng chờ đèn đỏ (cần kéo thẳng phủ lại mặt đường và bật `occluded`).

---

## 4. Quyết định chốt dùng pre-label cho Round 1 (thông báo cho A, B, C, D)

- **Chốt dùng pre-label làm khung khởi đầu cho:** `drivable` (`sam2.1_b`), `road_curb` (`sam2.1_b`), và `traffic_light` (`yolo26s`, bắt buộc kiểm màu & xoá hộp đếm ngược). **Gán tay bổ sung trực tiếp ở keyframe + nội suy CVAT cho:** `lane` (máy bỏ sót `100%` trên `c03`) và biển báo Việt Nam (`traffic_sign`).
- **Lý do (2 dòng dựa trên dữ liệu kiểm tra thực tế trên `c03`):**
  1. Model trên `c03` tạo được `15` track nhưng **bỏ sót toàn bộ `lane` (`0` track)** và bỏ sót biển cấm Việt Nam (`c03 f00–f04`), nên không thể giữ nguyên pre-label cho 2 lớp này.
  2. Lớp `drivable` và `traffic_light` dùng được để tiết kiệm thời gian vẽ khung/vùng ban đầu, nhưng bắt buộc sửa thủ công phần `sam2.1_b` khoét lỗ quanh xe máy (`track #0`), nối lại `road_curb` (`track #1`), xoá hộp đếm ngược (`track #8`) và ghi lại `≥ 2` chỗ đã sửa trên mỗi clip.
