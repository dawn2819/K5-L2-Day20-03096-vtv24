# Báo cáo đánh giá Pre-label (`prelabel_report.md`)

- **Nhóm:** `vtv24` (`teamA`)
- **Clip thử (Task 2 · 10:20–10:35):** `c03` (Hùng Vương, Hà Nội — `20` frame, `1280×720`, giao lộ có đèn)
- **Phụ trách tổng hợp:** Vai E — Bùi Thảo Linh (`2A202603093`) (nhận model & `cvat_export/prelabel/vtv24_c03_prelabel.xml` từ vai A — Đinh Hồng Hải; nhận bản quy đổi `cvat_export/prelabel/teamA_c03_prelabel_cvat.xml`, bản sửa `cvat_export/prelabel/teamA_c03_edited_b.xml`, bảng kiểm 5 track đầu `id=0..4` và kết quả `prelabel_eval.py` từ vai B — Vũ Văn Đằng)

---

## 1. Model thực chạy & phạm vi áp dụng

| Lớp nhãn (Road v2.0) | Model thực chạy (offline · RTX 2050) | Thời gian `c03` | Ghi chú kỹ thuật & quy đổi schema |
| --- | --- | --- | --- |
| `traffic_light` | `yolo26s.pt` (+ HSV color smoothing) | gộp `12.95s` | Chỉ phát hiện theo COCO; có gộp nhầm đồng hồ đếm ngược (`track #8`) và sinh nhiều box rời. |
| `traffic_sign`, `lane` | `yoloe-26s-seg.pt` | gộp `12.95s` | Trên `c03`, `lane` ra **0 track**; `traffic_sign` ra 3 track (`id=15, 17, 19`). |
| `drivable`, `road_curb` | `sam2.1_b.pt` | gộp `12.95s` | `drivable` tự khoét lõm quanh 3 xe máy đứng chờ đèn đỏ; `road_curb` chỉ bắt `f12..f19` bám lệch. |

> **Quy đổi schema:** B đã dùng [code/prelabel/convert_prelabel_cvat.py](code/prelabel/convert_prelabel_cvat.py) chuyển `vtv24_c03_prelabel.xml` sang [teamA_c03_prelabel_cvat.xml](cvat_export/prelabel/teamA_c03_prelabel_cvat.xml) khớp hoàn toàn với [cvat_labels.json](cvat_labels.json) (`red → do`, `information → chi_dan`, `other → phu`) và sắp tăng dần `id=0..19` để đối chiếu.

---

## 2. Kết quả kiểm tra trên clip thử `c03` (`15` track gốc)

### 2.1. Kiểm tra tay 5 track đầu (`id = 0..4`) do B thực hiện ([prep_B.md](docs/planning/prep_B.md))

| ID gốc | Lớp | Frame trong XML gốc | Kết quả (`giữ / sửa / xoá`) | Chi tiết kiểm tra & thao tác của B |
| ---: | --- | --- | --- | --- |
| `0` | `drivable` | `f00..f19` (`6` kf) | **Sửa** | SAM2 khoét lõm quanh 3 xe máy đứng chờ đèn đỏ (`f08..f19`); kéo thẳng cạnh trên phủ qua xe máy (`occluded=1`). |
| `1` | `road_curb` | `f12..f19` (`3` kf) | **Sửa** | Thiếu hẳn `f00..f11` và đoạn `f12..f19` bám lệch theo bánh xe máy; vẽ lại đủ `f00..f19` bám mép bó vỉa phải. |
| `2` | `traffic_light` | `f00..f19` (`6` kf, `do`) | **Giữ** | Box khớp sát cụm đèn đỏ xa bên trái xuyên suốt `f00..f19`, màu `do` ổn định (`IoU=0.964` → `accept`). |
| `3` | `traffic_light` | `f00..f19` (`6` kf, `do`) | **Giữ / sửa nhẹ** | Theo sát cụm đèn đỏ trên cao bên phải `f00..f19`, không đổi ID (`IoU=0.863` sau chỉnh viền keyframe). |
| `4` | `traffic_light` | `f00..f09` (`7` kf, `do`) | **Sửa** | Đèn cột phải còn rõ tới `f15` (`outside=1` tại `f16`) nhưng bị đóng sớm ở `f09` và dính accel `12.1px` tại `f05`; nối thông `f00..f15`. |

- **Tổng kết phần B kiểm tay (`id=0..4`):** Kiểm `5` track máy: **giữ `2`** (`#2`, `#3` — hoặc `1` giữ `#2`, `4` sửa nếu tính chỉnh viền `#3`), **sửa `3`** (`#0`, `#1`, `#4`), **xoá `0`**; vẽ thêm `2` track bị bỏ sót (`#20` `lane` `lien/vang` từ `f00`, `#21` `traffic_sign` `cam` `f00..f01`, `outside=1` tại `f02`).
- **Phần kiểm tay 5 track sau (`id=5, 6, 7, 8, 10`) của D:** D đặt khung máy cạnh các track đèn B giữ lại (`#2`, `#3`, `#4`) trên frame gốc. Kết quả: **xoá cả 5**, khớp với `prelabel_eval.py` ở mục 2.2.

| ID gốc | Lớp | Frame trong XML gốc | Kết quả | Ghi chú của D (frame kiểm) |
| ---: | --- | --- | --- | --- |
| `5` | `traffic_light` | `f00..f05` (`3` kf, `do`) | **Xoá** | f04: khung 17×14 px nằm sát bên trái đèn `#3` trên cần vươn. Đây là **đồng hồ đếm ngược** màu đỏ, không phải đèn (`EC-07`). |
| `6` | `traffic_light` | `f01..f09` (`4` kf, `do`) | **Xoá** | f05: khung 13×15 px chỉ ôm bóng đèn đỏ, nằm **bên trong** khung `#4` của cùng một cụm đèn trên cột phải. Trùng vật với `#4`. |
| `7` | `traffic_light` | `f04..f19` (`7` kf, `do`) | **Xoá** | f08: khung 9×8 px nằm ngay bên phải cụm đèn xa `#2`. Đây là đồng hồ đếm ngược của cụm đèn xa; nhỏ, sát ngưỡng 8 px (`EC-01`, `EC-07`). |
| `8` | `traffic_light` | `f04..f19` (`6` kf, `do`) | **Xoá** | f08: khung 32×25 px là **cùng đồng hồ đếm ngược** với `#5`. Model tách một vật thành 2 track (`#5` f00–f05, `#8` f04–f19), lại chồng nhau ở f04–f05. |
| `10` | `traffic_light` | `f09..f15` (`4` kf, `do`) | **Xoá** | f11: khung 34×61 px **lệch sang phải** cụm đèn `#4`, phần lớn rơi vào thân cột xám. Không ôm vật thật nào. |

- **Nhận xét của D:**
  - Cả 5 track là `traffic_light` do `yolo26s` sinh ra quanh 3 cụm đèn thật mà B đã giữ (`#2`, `#3`, `#4`). Lỗi chia 3 dạng:
    - Đồng hồ đếm ngược bị nhận là đèn (`#5`, `#7`, `#8`).
    - Khung trùng một phần với đèn thật (`#6`).
    - Khung lệch khỏi vật (`#10`).
  - Riêng đồng hồ đếm ngược trên cần vươn bị tách thành 2 track (`#5`, `#8`). `prelabel_eval.py` vẫn ghi `0` ID switch vì cả hai đều bị xoá, không ghép được với track nào sau sửa.
  - **Đề xuất:** với lớp `traffic_light`, chỉ giữ khung khi cùng lúc thoả hai điều kiện: tỉ lệ cao/rộng > 1,5 (đèn dọc), và không nằm trong khung đèn khác. Bộ lọc này loại được 4/5 track (`#5`, `#6`, `#7`, `#8`) mà vẫn giữ `#2`, `#3`, `#4`. Riêng `#10` (34×61 px, tỉ lệ 1,8) vẫn lọt qua, phải xoá tay.

### 2.2. Đo tự động toàn bộ `15` track gốc bằng `prelabel_eval.py` (`teamA_c03_prelabel_cvat.xml` → `teamA_c03_edited_b.xml`)

- **Mẫu số track máy (`n_pre_tracks`):** **`15`** track (`1` `drivable`, `1` `road_curb`, `10` `traffic_light`, `3` `traffic_sign`, `0` `lane`)
- **Số track sau sửa (`n_edited_tracks`):** **`9`** track
- **Số lần ID switch trước khi sửa (`raw_id_switches`):** **`0`** lần

| Hạng mục | Số track | Tỉ lệ trên mẫu số máy (`N = 15`) | Chi tiết các track ID |
| --- | ---: | ---: | --- |
| **Giữ (`accept`)** | **`2`** | **`13.3%`** | `id=2` (`traffic_light`, score `0.964`), `id=19` (`traffic_sign`, score `0.927`) |
| **Sửa (`edit`)** | **`3`** | **`20.0%`** | `id=0` (`drivable`, `0.885`), `id=17` (`traffic_sign`, `0.876`), `id=3` (`traffic_light`, `0.863`) |
| **Xoá (`delete`)** | **`10`** | **`66.7%`** | `id=1` (`road_curb` đoạn ngắn lệch), `id=4, 5, 6, 7, 8, 10, 11, 13` (`traffic_light` mảnh rời/đếm ngược `#8`), `id=15` (`traffic_sign` sai) |
| **Bỏ sót (`missed`)** | **`4`** | **`44.4%`** *(trên `9` track sau sửa)* | `#1` (`road_curb` đủ `f00..19`), `#4` (`traffic_light` `f00..15`), `#20` (`lane` vàng kép `f00..19`), `#21` (`traffic_sign` cấm rẽ trái `f00..01`) |

> **Giải thích chênh lệch giữa đếm tay của B và `prelabel_eval.py`:** Khi kiểm tay `id=0..4`, B xếp `#1` (`road_curb`) và `#4` (`traffic_light`) vào nhóm **Sửa** vì chỉnh/nối dài trực tiếp trên ID cũ; khi chạy `prelabel_eval.py`, do bản gốc `#1` thiếu 12 frame đầu (`f00..f11`) và `#4` thiếu 6 frame cuối (`f10..f15`) nên dưới ngưỡng trùng lặp tự động và bị tách thành cặp `delete + missed`.

---

## 3. Ba dẫn chứng model bỏ sót / sai tiêu biểu trên `c03` (đã ghi vào `edge_cases.csv`)

1. **Vị trí 1 (`c03`, `f00–f04`, lớp `traffic_sign` — `EC-05`):** Biển **cấm rẽ trái** nền trắng viền đỏ bên phải giao lộ Hùng Vương không được `yolo26s` (COCO) và `yoloe-26s-seg` phát hiện ổn định (B đã vẽ bù track `#21` `f00..f01`, `outside=1` tại `f02`).
2. **Vị trí 2 (`c03`, `f00–f19`, lớp `lane` — `EC-06`):** **Vạch vàng kép tim đường** dưới bóng cây đường Hùng Vương bị bỏ sót hoàn toàn (`0` track `lane` trong toàn bộ `15` track máy) do tương phản thấp dưới bóng râm (B đã vẽ tay bù track `#20` `lien/vang`).
3. **Vị trí 3 (`c03`, `f04–f19` & `f00–f19`, `traffic_light` & `drivable` — `EC-07`):** `yolo26s` nhận nhầm **đồng hồ đếm ngược (`track #8`)** thành một `traffic_light` riêng (`delete`), đồng thời `sam2.1_b` **khoét lõm vùng `drivable` (`track #0`)** quanh 3 xe máy đứng chờ đèn đỏ (cần kéo thẳng phủ lại mặt đường và bật `occluded=1`).

---

## 4. Quyết định chốt dùng pre-label cho Round 1 (thông báo cho A, B, C, D)

- **Chốt dùng pre-label làm khung khởi đầu cho:** `drivable` (`sam2.1_b`), `road_curb` (`sam2.1_b`) và `traffic_light` (`yolo26s`, bắt buộc kiểm màu & xoá hộp đếm ngược/rác). **Gán tay bổ sung trực tiếp ở keyframe + nội suy CVAT cho:** `lane` (`0` track từ máy) và biển báo Việt Nam (`traffic_sign`).
- **Lý do (2 dòng dựa trên số liệu đo thực tế trên `c03`):**
  1. Trên mẫu số `15` track máy của `c03`, tỉ lệ giữ nguyên chỉ đạt **`13.3%` (`2/15`)**, sửa **`20.0%` (`3/15`)**, phải xoá tới **`66.7%` (`10/15`)** (chủ yếu hộp đèn rời và đồng hồ đếm ngược `#8`) với `0` ID switch và bỏ sót `100%` lớp `lane`.
  2. Giữ lại pre-label ở `drivable`, `traffic_light` giúp dựng khung nhanh (~`13s`/clip), nhưng người gán bắt buộc sửa thủ công vùng khoét quanh xe máy (`#0`), nối dài `road_curb` (`#1`), vẽ mới `lane`/`traffic_sign` Việt Nam và ghi nhận tối thiểu `2` chỗ đã sửa trên mỗi clip.
