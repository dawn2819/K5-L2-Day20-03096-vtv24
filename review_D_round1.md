# Review Round 1 – Reviewer D

**Nguồn bài review** (mỗi file mở thành một task CVAT riêng):
- A: `feat/role-a-prelabel-and-code`, CVAT task 21–24
- B: `feat/role-b-annotations-v0`, CVAT task 25–28
- C: `feat/role-c-annotations-v0`, CVAT task 29–32

**Cách review:** D đi qua bài trên CVAT và tóm tắt lỗi. Từng lỗi được đối chiếu tổng thể trên CVAT (không xem hết từng frame) và đếm bằng số liệu lấy từ file XML.

## A – bỏ qua, không chấm

- Branch của A chỉ có file **pre-label** cho c01–c04, chưa có bản gán nhãn `ann1`.
- Ghi nhận để tham khảo:
  - Polygon `drivable` có số điểm khác nhau giữa các keyframe (chênh tới 1,8×, ở c03), nên phần nội suy bị rối: c04 thành hình zig-zag, c02 có mũi nhọn đâm vào xe máy, c01 cắt ngang ô tô.
  - `road_curb` không nằm đúng mép đường (c04 vắt chéo giữa mặt đường).
  - c02 và c04 không track nào có `outside` hay `occluded`.
- **Quyết định:** không chấm. Nhóm dùng bài của C làm chính.

## B – sửa

| Lỗi | Phạm vi | Mã / mức | Việc B cần làm |
|---|---|---|---|
| `drivable` bật `occluded` ở **100%** shape | c01, c02, c05, c06 | QCV-24 · chính | Tắt `occluded` ở mọi shape `drivable` (theo CR-1) |
| `lane` không bám sát vạch sơn | c05, c06 | sai vị trí (mã QC1, tra slide Day 11) · chính | Kéo lại các điểm của polyline cho trùng vạch |
| `crosswalk` lệch, rộng hơn vạch thật, lấn xuống dưới ô tô | c05, f08–f17 | sai vị trí · chính | Thu polygon về đúng phần vạch |

## C – ổn nhất, lấy làm khung cho guideline v1

| Lỗi / việc | Phạm vi | Mã / mức | Việc C cần làm |
|---|---|---|---|
| Thiếu `road_curb` (A có 2 track, B có 1 track trên cùng clip) | c01 (`c01_ann3`) | thiếu nhãn · chính | Bổ sung `road_curb` |
| `drivable` chỉ vẽ làn đang chạy | c01, c07 | không phải lỗi, đổi theo CR-2 | Mở rộng tới mép đường / dải phân cách cứng |
| Tên file thiếu mã nhóm / người gán (`teamA_c07.xml`, `teamA_c08.xml`) | c07, c08 | QCD-27 · nhẹ | Đổi thành `vtv24_cNN_ann3.xml` |

Tên file của B cũng đang là `teamA_…`, cần đổi theo QCD-27.

## Đề xuất sửa guideline (gửi qua Google Form của lớp)

### CR-1 · `drivable` không dùng cờ `occluded`

- **Bằng chứng:** B bật `occluded` ở 100% shape `drivable` của c01, c02, c05, c06. Các người gán khác không bật.
- **Quy tắc đang dùng:** v0 chỉ ghi "đánh dấu occluded khi bị xe che", không nói rõ có áp dụng cho `drivable` hay không.
- **Quy tắc đề xuất:** polygon `drivable` được vẽ vòng tránh xe và người, nên **không bật** `occluded` cho `drivable`. Cờ `occluded` chỉ dùng cho `lane`, `road_curb`, `crosswalk`, `stop_line`, `road_arrow`, `road_text`, `traffic_light`, `traffic_sign`.
- **Ảnh hưởng:** 4 track `drivable` của B (80 shape). Không ảnh hưởng track của C, D.

### CR-2 · Phạm vi `drivable`

- **Bằng chứng:** ở c01 và c07, C chỉ vẽ làn đang chạy. Ở c09 và các clip của B, nhãn phủ cả mặt đường, trừ phần có xe.
- **Quy tắc đang dùng:** v0 chỉ ghi "vùng xe chạy được (polygon)".
- **Quy tắc đề xuất:**
  - `drivable` gồm toàn bộ mặt đường xe chạy được giữa hai mép đường hoặc dải phân cách cứng, kể cả làn ngược chiều.
  - Vạch sơn (đứt hay liền) không làm ranh giới. *(Đã đổi sau review: bản đầu dừng ở vạch liền; c09 có 2 vạch liền nằm trong vùng xe chạy nên nhóm bỏ điều kiện này.)*
  - Luôn vẽ vòng tránh xe và người.
- **Ảnh hưởng:** `drivable` của C ở c01, c07 phải mở rộng; c02, c08 cần soát lại. B và D giữ nguyên phạm vi.
