# Guideline v0 – Road/SVM (nhóm đã thống nhất)

Áp dụng cho 10 clip c01–c10 (`sources.csv`). Mọi thay đổi sau bản này **chỉ qua form đề xuất** và ghi vào `changelog.md`.

## 1. Lớp được gán (theo Guideline Road v2.0)

Chỉ gán **phần tử đường**:

| Lớp | Cách vẽ | Thuộc tính bắt buộc |
|---|---|---|
| `lane` | polyline theo vạch làn | `type`: liền / đứt · `color`: trắng / vàng |
| `road_curb` | polyline theo mép đường | — |
| `crosswalk` | polygon | — |
| `drivable` | polygon vùng xe chạy được | — |
| `traffic_light` | khung chữ nhật | `color`: đỏ / vàng / xanh / tắt / không rõ |
| `traffic_sign` | khung chữ nhật | `group`: cấm / nguy hiểm / hiệu lệnh / chỉ dẫn / phụ |
| `stop_line` | polyline | — |
| `road_arrow` | polygon | — |
| `road_text` | polygon | — |

**Không gán** xe máy, ô tô, xe tải, xe buýt, người đi bộ, người đi xe đạp. Khi các vật này che một phần tử đường, phần tử đó vẫn được gán và **đánh dấu `occluded`** (cờ occluded của CVAT).

Lý do chọn lớp / lớp ưu tiên: `[nhóm điền, kèm số từ contact sheet, ví dụ "lane có ở x/10 clip"]`

## 2. Quy tắc cho video

1. **Giữ ID:** vật còn trong cảnh thì giữ nguyên một ID suốt clip; không gộp hai vật vào một ID.
2. **Bị che:** vạch / biển bị xe che rồi hiện lại — chắc chắn là cùng vật thì giữ ID cũ và đánh `occluded` ở các frame bị che; không chắc thì mở track mới và ghi edge-case log.
3. **Kết thúc track:** khi vật ra khỏi khung hình (hoặc không còn nhìn thấy phần nào), kết thúc track ở frame đó.
4. **Mở track mới:** chỉ khi vật mới xuất hiện lần đầu trong khung hình.
5. **Đổi thuộc tính:** chỉ đổi khi thực tế đổi (ví dụ đèn chuyển màu), đổi đúng tại frame đó; không để thuộc tính nhảy qua lại giữa hai frame liền nhau.

Vẽ ở keyframe, để CVAT nội suy, chỉ sửa frame bị lệch.

## 3. Vùng không gán

Chữ giờ / tốc độ / GPS in trên hình · nắp capo · vết bẩn hoặc phản chiếu trên kính.

## 4. Ca còn chưa rõ (đưa vào edge-case log)

- Bị che tối đa bao nhiêu frame thì vẫn giữ ID cũ?
- Vạch đứt: cả đường là 1 track hay mỗi đoạn 1 track?
- Biển / đèn ở xa, nhỏ dưới bao nhiêu px thì không gán?
- Đèn đếm ngược, đèn cho người đi bộ: có gán `traffic_light` không?
- `drivable` có tính phần đường đang có xe máy đỗ sát lề không?
