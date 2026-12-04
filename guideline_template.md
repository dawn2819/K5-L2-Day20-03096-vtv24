# Guideline Gán Nhãn Video Road/SVM — Phiên bản `[v0 / v1]` (Khung 1 trang)

**Nhóm:** `[teamX]` · **Ngày:** `04/12/2026` · **Phụ trách:** `[E (v0) / B (v1)]` · **Dữ liệu:** `[10]` clip × 20 frame (`[200]` frame) · **Chuẩn nền:** Road v2.0

> **Nguyên tắc chung:** Không gán xe máy, ô tô, xe tải, xe buýt, người đi bộ, người đi xe đạp. Khi các đối tượng này che khuất phần tử đường, giữ nhãn phần tử đường và đánh dấu **`occluded`**. Sửa quy tắc bắt buộc qua Google Form (ghi mã `cr_id`).

---

## 1. Lớp nhãn đã chọn (4–5 lớp từ Road v2.0) & Lý do có số liệu

*(9 lớp tham chiếu Road v2.0: `lane` [polyline], `road_curb` [polyline], `crosswalk` [polygon], `drivable` [polygon], `traffic_light` [bbox+màu], `traffic_sign` [bbox+nhóm], `stop_line` [polyline], `road_arrow` [polygon/bbox], `road_text` [polygon/bbox])*

- **Lý do chọn (trích số liệu từ `contact_sheet.jpg`):** `[VD: .../10 clip là hẻm không vạch nên ưu tiên drivable và traffic_sign; .../10 clip là giao lộ có đèn...]`

| STT | Tên lớp | Hình vẽ | Thuộc tính bắt buộc | Quy ước ranh giới & ngoại lệ (`v1` ghi mã `CR-...`) |
| --- | --- | --- | --- | --- |
| 1 | `[VD: lane]` | `polyline` | `[type, color, occluded]` | `[...]` |
| 2 | `[VD: drivable]` | `polygon` | `[occluded]` | `[...]` |
| 3 | `[VD: traffic_light]` | `bbox` | `[color, occluded]` | `[...]` |
| 4 | `[VD: traffic_sign]` | `bbox` | `[group, occluded]` | `[...]` |
| 5 | `[Lớp 5 nếu có]` | `[...]` | `[...]` | `[...]` |

---

## 2. Năm quy tắc bắt buộc cho video (A soạn · E chuẩn hóa)

1. **Giữ ID (`QCV-21`):** Mỗi vật giữ **1 ID duy nhất** suốt 20 frame khi còn trong cảnh; tuyệt đối không gộp 2 vật vào 1 ID.
2. **Xử lý bị che (`occluded`):** Khi xe/người che một phần hoặc toàn phần nhưng còn đoán chắc vị trí → đánh dấu `occluded`. Nếu khuất quá `[N]` frame rồi hiện lại: chắc là cùng vật → giữ ID cũ; không chắc → mở track mới và ghi `edge_cases.csv`.
3. **Kết thúc track (`QCV-24`):** Khi vật ra khỏi khung hình hoặc bị che quá ngưỡng không xác định được → kết thúc track (`outside="1"`) đúng tại frame biến mất.
4. **Mở track mới:** Chỉ mở track mới khi vật mới xuất hiện trong cảnh, tách nhánh rõ ràng, hoặc hiện lại sau khi bị che lâu không chắc cùng ID cũ.
5. **Đổi thuộc tính & Nội suy (`QCV-22`, `QCV-23`):** Chỉ đổi thuộc tính (VD màu đèn) **đúng tại frame đổi thật**, không nhảy qua lại (flicker). Vẽ/sửa tại keyframe, cho CVAT nội suy và rà lại đủ 20 frame để không giật `> 10 px`.

---

## 3. Vùng không gán (B liệt kê) & Quyền riêng tư (`QCD-26`)

- **Vùng loại trừ không gán:** `[Chữ ngày/giờ, tốc độ, GPS in trên hình; nắp capo/đầu xe gắn camera; vết bẩn/lóa kính]`
- **Bổ sung lỗi dữ liệu loại D (Task 5):** `[Ghi vùng/clip cụ thể + ghi vào cột note của sources.csv]`
- **Quyền riêng tư (`QCD-26`):** Mọi ảnh đưa ra ngoài thư mục nhóm (Google Form, Sheet chung, Slide) phải **làm mờ biển số xe, mặt người và che dòng tọa độ GPS** (D kiểm trước khi gửi).

---

## 4. Ca còn chưa rõ (`v0`) / Cập nhật được duyệt (`v1`)

- **Ca mở từ 3 frame thử (`EC-01`…`EC-03`):** `[1) Clip/frame ... hai cách hiểu ...; 2) ...; 3) ...]`
- **Thay đổi trong `v1` (chỉ ghi ca coach `Approve`):** `[CR-teamX-01: ... | CR-teamX-02: ...]`
