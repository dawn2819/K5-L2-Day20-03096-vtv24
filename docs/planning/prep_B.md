# Hồ sơ khởi động & tác nghiệp vai B (`prep_B.md`)

- **Vai trò:** `B` — **Vũ Văn Đằng (`2A202603046`)** · Nhóm `vtv24` (tiền tố ảnh/XML hiện dùng: `teamA`)
  - **Round 1 (T0–T5):** **Annotator 2** — kiểm pre-label `c03` (T2, track `0..4`), gán độc lập `c01_ann2`, `c02_ann2` (overlap) rồi `c05`, `c06` (riêng của B) — tổng `80` frame Round 1.
  - **Round 2 (Task 6):** **Guideline owner** — kiểm `QCD-25..27` (`code/check_dataset.py`), đối chiếu `team-gold` (`code/iaa_video.py --gold`), rà `qc2_sheet.csv` (≥ 60 nhãn không trùng) và chốt memo 5 dòng trong [decision.md](../../decision.md).
  - **Task 7:** **Slide 5** (Quyết định + bài học) trong [present_template.md](../../present/present_template.md) / [present_template.html](../../present/present_template.html).
- **Đối chiếu:** [plan_B.md](plan_B.md) · [guideline_v0.md](../guideline/guideline_v0.md) · [guideline_v0.pdf](../../guideline_v0.pdf) · [cvat_labels.json](../../cvat_labels.json) · [prelabel_report.md](../../prelabel_report.md)
- **Trạng thái phối hợp A & E:** Việc báo A và E (nguồn video hiện tại, mốc cắt `sources.csv`, bộ nhãn `cvat_labels.json`, guideline v0) **đã thực hiện**.

---

## 1. Kết quả kiểm tra điểm khởi đầu của B

- **Dữ liệu (`python code/check_dataset.py`):**
  - `10` clip × `20` JPG = `200` frame (`1280×720` ngang), `200` hash SHA-256 duy nhất, tiền tố `teamA`.
  - Phân bố `sources.csv`: `giao lộ có đèn: 2` (`c01, c03`), `vạch rõ: 3` (`c04, c05, c10`), `hẻm/vạch mờ: 2` (`c02, c08`), `nhiều biển: 3` (`c06, c07, c09`); overlap: `c01, c02`.
  - Cảnh báo duy nhất từ script: `only 1 unique source video(s) across 10 clips` (cùng video YouTube `-dmbiBVPVZg`, `CC BY` — đã báo A/E; ghi nhận hướng xử lý của coach khi chốt `decision.md`).
- **Kiểm tra `c07` (*Bưởi, Hà Nội*) theo lưu ý của C:**
  - Qua kiểm tra trực quan `frames/c07/teamA_c07_001.jpg`, `010.jpg`, `020.jpg`: xe buýt `MINH TÂN` che giữa đường, nhưng phía lề phải vẫn thấy `2` biển (`trạm xe buýt` và biển cảnh báo tam giác vàng khuất tán cây ở `f010–f020`). Giữ `c07` là `nhiều biển` thì nhóm có `3` clip; kể cả khi đổi phân loại `c07` thì nhóm vẫn còn `c06` và `c09` (`2` clip `nhiều biển`, đạt ngưỡng `>= 2`).
- **Hiện trạng thư mục nộp & mẫu phiếu (trên nhánh `feat/role-b-annotations-v0`):**
  - `cvat_export/v0/`: đã bổ sung đủ `4` XML Round 1 của B (`teamA_c01_ann2.xml`, `teamA_c02_ann2.xml`, `teamA_c05_ann2.xml`, `teamA_c06_ann2.xml`) bên cạnh `4` XML của C (`c01_ann3`, `c02_ann3`, `c07`, `c08` — bản thủ công mới đang ở `origin/feat/role-c-annotations-v0`) và `teamA_c10_ann5.xml` của E.
  - `qc2_sheet.csv`: mới có 1 hàng tiêu đề (chờ T6).
  - `group.md`: đã điền hàng **B** = `Vũ Văn Đằng (2A202603046)`.
  - **T2 (`c03`):** Đã gửi kết quả kiểm `c03` cho E.

---

## 2. Pre-label đã lấy từ nhánh A & quy đổi sang `cvat_labels.json`

Từ nhánh `origin/feat/role-a-prelabel-and-code`, đã trích nguyên bản gốc (để C đếm ID switch trước sửa và đối chiếu `prelabel_eval.py`) và tạo bản tương thích `cvat_labels.json` bằng [code/prelabel/convert_prelabel_cvat.py](../../code/prelabel/convert_prelabel_cvat.py) (sắp xếp `<track>` theo `id` tăng dần để khớp thứ tự `0, 1, 2, 3, 4` khi nạp lên CVAT):

| Clip | Bản gốc từ nhánh A (giữ nguyên cho C) | Bản tương thích `cvat_labels.json` (nạp vào CVAT) | Số track | Ghi chú rà khi mở CVAT |
| --- | --- | --- | ---: | --- |
| `c03` (T2) | `cvat_export/prelabel/vtv24_c03_prelabel.xml` | `cvat_export/prelabel/teamA_c03_prelabel_cvat.xml` | 15 | Kiểm 5 track đầu (`id=0..4`); track `#8` là đồng hồ đếm ngược; track `#15` (`other→phu`) cần xác nhận/xoá; thiếu `lane` và biển cấm rẽ trái `f00–f04`. |
| `c01` (T3) | `cvat_export/prelabel/vtv24_c01_prelabel.xml` | `cvat_export/prelabel/teamA_c01_prelabel_cvat.xml` | 14 | Track `#9`, `#12` (`other→phu`, trong đó `#12` là hộp đếm ngược); kéo `drivable` qua đuôi xe KIA bạc; vẽ thêm `lane`. |
| `c02` (T3) | `cvat_export/prelabel/vtv24_c02_prelabel.xml` | `cvat_export/prelabel/teamA_c02_prelabel_cvat.xml` | 3 | Chỉ có `drivable` + `2` `road_curb`; gán tay bổ sung `lane` và biển nếu đạt `>= 8 px`. |
| `c05`, `c06` | *(chưa có pre-label từ A)* | *(gán tay từ keyframe + nội suy CVAT)* | — | Làm sau khi xuất xong `c01_ann2` và `c02_ann2`. |

**Bảng quy đổi thuộc tính đã dùng (từ `configs/road_v2_video_labels.json` → `cvat_labels.json`):**

- `drivable`: bỏ thuộc tính `area_type` (`cvat_labels.json` không có thuộc tính cho lớp này).
- `road_curb`: giữ nguyên (không có thuộc tính).
- `traffic_light`: bỏ `type`, `facing`, `edge_zone`; quy `color`: `red → do`, `yellow → vang`, `green → xanh`, `off → tat`, `unknown → khong_ro`.
- `traffic_sign`: bỏ `facing`, `edge_zone`; quy `group`: `prohibitory → cam`, `warning → nguy_hiem`, `mandatory → hieu_lenh`, `information → chi_dan`, `supplementary → phu`, `other → phu` *(đã đánh dấu các track `#15` ở `c03` và `#9, #12` ở `c01` để B rà tay)*.
- `lane` *(dự phòng)*: `type`: `dashed / double_dashed / other → dut`, `solid / double_solid / solid_dashed → lien`; `color`: `white / other → trang`, `yellow → vang`.

---

## 3. Lệnh khởi động trên CVAT local (`http://localhost:8080`)

Script của B: [code/cvat_setup/setup_cvat_b.py](../../code/cvat_setup/setup_cvat_b.py) (tự kiểm tra task có sẵn từ C và **không ghi đè** task đã có nhãn đang làm).

```powershell
# 1. Kiểm tra dry-run cấu hình, 100 ảnh của B (c01, c02, c05, c06, c03) và file pre-label
python code/cvat_setup/setup_cvat_b.py --include-c03 --dry-run

# 2. Kiểm tra trên CVAT local xem C đã tạo task nào và task nào đang có nhãn dở
python code/cvat_setup/setup_cvat_b.py --include-c03 --status --username <cvat_username>

# 3. Tạo task còn thiếu và nạp pre-label tương thích (chỉ nạp vào task đang rỗng)
python code/cvat_setup/setup_cvat_b.py --include-c03 --import-prelabel --username <cvat_username>

# (Hoặc chỉ tạo & nạp riêng task c03 cho bước T2 trước:)
python code/cvat_setup/setup_cvat_b.py --clips c03 --import-prelabel --username <cvat_username>

# 4. Sau khi gán xong Round 1 (c01_ann2, c02_ann2, c05, c06), export ra cvat_export/v0/
python code/cvat_setup/setup_cvat_b.py --export v0 --username <cvat_username>

# 5. Tự kiểm lỗi QCV-21..24 trước khi gửi D/E
python code/check_tracks.py cvat_export/v0/teamA_c01_ann2.xml cvat_export/v0/teamA_c02_ann2.xml cvat_export/v0/teamA_c05_ann2.xml cvat_export/v0/teamA_c06_ann2.xml
```

---

## 4. Kết quả gán nhãn bằng tool + kiểm tra & sửa thủ công cho B (`code/prelabel/prelabel_b.py` + `code/prelabel/refine_b.py`)

Đã chạy tool offline (`YOLOP + YOLOv8n`) qua [code/prelabel/prelabel_b.py](../../code/prelabel/prelabel_b.py) (`cvat_export/prelabel/tool_b/`), đối chiếu trực quan từng clip trên lưới tọa độ và sửa toàn bộ lỗi/thiếu sót qua [code/prelabel/refine_b.py](../../code/prelabel/refine_b.py) với nội suy PCHIP mượt. Kiểm tra tự động bằng [code/check_tracks.py](../../code/check_tracks.py): **0 lỗi (`[QC PASSED: 0 issues across all exported XMLs]`)** trên cả 5 file.

| Clip | File XML đã xuất & kiểm tra | Số track | Những chỗ tool sai/thiếu đã được sửa lại |
| --- | --- | ---: | --- |
| `c01_ann2` | [teamA_c01_ann2.xml](../../cvat_export/v0/teamA_c01_ann2.xml) | 10 | Kéo `drivable` phủ qua đuôi KIA bạc (`occluded=1`), bổ sung `lane` phải (`dut/trang`, `occluded=1` f09..19), tách 2 track đèn (`xanh`, đóng `outside=1` f12 cho đèn phụ), giữ đủ `5` track `traffic_sign` (`hieu_lenh` + `cam`), loại bỏ banner quảng cáo & hộp đếm ngược. |
| `c02_ann2` | [teamA_c02_ann2.xml](../../cvat_export/v0/teamA_c02_ann2.xml) | 4 | Xoá chữ V khoét quanh xe máy ở `drivable` và loại phần đỗ xe máy sát lề phải; sửa lại `road_curb` trái/phải bám đúng mép rãnh vỉa hè; sửa `lane` vạch đứt trắng mờ giữa đường (`type=dut`, `color=trang`) thay cho 17 đoạn gãy của tool. |
| `c05_ann2` | [teamA_c05_ann2.xml](../../cvat_export/v0/teamA_c05_ann2.xml) | 8 | Khôi phục nửa trái `drivable` bị `YOLOP` cắt mất; tách đúng `2` `road_curb` trái/phải + `2` `lane` trắng đứt (`f00..f11`, đóng `outside=1` f12); thêm `crosswalk` (`f08..f17`, đóng `outside=1` f18) và `2` biển bên phải (`chi_dan` + `cam`) mà tool bỏ sót 100%. |
| `c06_ann2` | [teamA_c06_ann2.xml](../../cvat_export/v0/teamA_c06_ann2.xml) | 13 | Khôi phục `road_curb` dải phân cách vàng-đen trái, `2` `lane` trắng đứt, `4` `traffic_sign` (biển cấm rẽ trái/quay đầu đóng `outside=1` f08, biển cầu vượt, biển cấm xa, biển chỉ dẫn phải đóng `outside=1` f13), và `5` `traffic_light` (`xanh`, `tat`, `2` đèn `do` xa, `1` đèn `do` cạnh xe tải `f17..19`) — không gắn hộp đếm ngược. |
| `c03` *(T2)* | [teamA_c03_edited_b.xml](../../cvat_export/prelabel/teamA_c03_edited_b.xml) | 9 | Giữ `2` (`#2` đèn xa, `#19` biển chỉ dẫn), sửa `3` (`#0` `drivable` lấp lỗ quanh 3 xe máy, `#17`, `#3`), bổ sung `road_curb` phải đủ `f00..19`, nối thông `#4` đến `f15` (`outside=1` f16), thêm vạch vàng kép tim đường (`#20`, `lien/vang`) và biển cấm rẽ trái (`#21`, `f00..01`, `outside=1` f02), xoá các track nhiễu/đếm ngược. |

*(Ảnh preview đối chiếu đã lưu tại `cvat_export/prelabel/tool_b/refined_preview_c01.jpg`, `c02.jpg`, `c03.jpg`, `c05.jpg`, `c06.jpg`.)*

### T2 · Kiểm 5 track đầu của `c03` (ID gốc `0, 1, 2, 3, 4` — **đã gửi E**)

| ID gốc | Lớp | Frame trong XML gốc | Kết quả (`giữ / sửa / xoá`) | Chi tiết kiểm tra & thao tác của B |
| ---: | --- | --- | --- | --- |
| `0` | `drivable` | `f00..f19` (`6` kf) | **Sửa** | SAM2 khoét lõm quanh 3 xe máy đứng chờ đèn đỏ (`f08..f19`); kéo thẳng cạnh trên phủ qua xe máy (`occluded=1`). |
| `1` | `road_curb` | `f12..f19` (`3` kf) | **Sửa** | Thiếu hẳn `f00..f11` và đoạn `f12..f19` bám lệch theo bánh xe máy; vẽ lại đủ `f00..f19` bám mép bó vỉa phải từ gần ra xa. |
| `2` | `traffic_light` | `f00..f19` (`6` kf, `do`) | **Giữ** | Box khớp sát cụm đèn đỏ xa bên trái xuyên suốt `f00..f19`, màu `do` ổn định (lưu ý `prelabel_eval` trên bản đã sửa đạt `IoU=0.964` → `accept`). |
| `3` | `traffic_light` | `f00..f19` (`6` kf, `do`) | **Giữ / sửa nhẹ** | Theo sát cụm đèn đỏ trên cao bên phải `f00..f19`, không đổi ID; giữ nguyên làm khung, chỉnh nhẹ viền keyframe nếu cần. |
| `4` | `traffic_light` | `f00..f09` (`7` kf, `do`) | **Sửa** | Đèn gắn cột bên phải vẫn còn rõ tới `f15` (`outside=1` tại `f16`) nhưng bị pre-label đóng sớm ở `f09` và dính `QCV-23` accel `12.1px` tại `f05`; nối thông `f00..f15`. |

- **Dòng tổng gửi E (5 track đầu):** Đã kiểm `5` track máy (`id=0..4`), giữ `2` (`#2`, `#3` — hoặc `1` giữ `#2`, `4` sửa nếu tính chỉnh viền `#3`), sửa `3` (`#0`, `#1`, `#4`), xoá `0` *(đồng hồ đếm ngược `#8` nằm ở nhóm `6–10` của D)*. Đã thêm `2` track máy bỏ sót chính (`#20` `lane` `lien/vang` từ `f00`, `#21` `traffic_sign` `cam` từ `f00..f01`, `outside=1` `f02`).

### T3 · Ghi nhận `>= 2` chỗ B thực sự sửa pre-label (đối chiếu báo cáo nhóm)

| Clip | Track ID | Frame | Trước khi sửa (pre-label) | Sau khi B sửa |
| --- | --- | --- | --- | --- |
| `c01_ann2` | `drivable` (`#0`) | `f00..f19` | Khoét lõm quanh đuôi xe KIA bạc & xe máy | Kéo thẳng polygon phủ mặt đường qua xe bị che (`occluded=1`) |
| `c01_ann2` | `lane` (`#2`), `traffic_sign` (`#9`) | `f00..f19` | Bỏ sót hoàn toàn `lane` (`0` track); `#12` gán nhầm hộp đếm ngược `21` là biển | Vẽ bổ sung `lane` (`dut/trang`, `occluded=1` `f09..19`), xoá `#12` đếm ngược & banner nhiễu `#9` |
| `c02_ann2` | `drivable` (`#0`), `lane` (`#1`) | `f00..f19` | Khoét chữ V quanh xe máy giữa đường & lấy vào hàng xe máy đỗ lề phải; thiếu `lane` | Phủ mượt qua xe máy đi thẳng, trừ vùng xe máy đỗ sát lề; vẽ thêm `lane` trắng đứt mờ |
| `c02_ann2` | `road_curb` (`#2, #3`) | `f00..f19` | `tool` bám lệch lên vỉa hè / cắt đứt nhiều mảnh | Kéo 2 polyline mượt từ gần ra xa bám đúng mép rãnh bó vỉa (`occluded=1` khi bị xe che) |

---

### T4 & T5 · Đối chiếu `B–C` mới nhất & nháp gửi D / E

*(Đối chiếu `cvat_export/v0/teamA_c01_ann2.xml`, `teamA_c02_ann2.xml` của B với bản thủ công mới `source="manual"` trên nhánh `origin/feat/role-c-annotations-v0` bằng `iaa_video.py --pair`.)*

| Clip | Cặp | F1 tổng | Lệch vạch (px) | Kappa | ID switch | 3 điểm đồng thuận thấp nhất |
| --- | --- | ---: | ---: | ---: | ---: | --- |
| `c01` | `B–C_v0` | `0.291` | `11.13` | `0.596` | `1` | `drivable` (`F1=0.000`), `road_curb` (`F1=0.000`), `lane.type` (`kappa=0.000`, `lane F1=0.367`), `traffic_light` (`0.192`), `traffic_sign` (`0.455`, `group kappa=0.000`) |
| `c02` | `B–C_v0` | `0.500` | `14.59` | — | `0` | `drivable` (`F1=0.000`), `lane` (`F1=0.000`), `road_curb` (`1.000`) |

- **Nội dung gợi ý cho D điền cột `ann2_action` (`edge_cases.csv`):**
  - `EC-01` (`c10`, đèn xa `3–5 px`): Không gán đèn/biển `< 8 px` theo ngưỡng mở track `QCV-24` trong `guideline_v0.md` Mục 2.3.
  - `EC-02` (`c10`, vạch đứt ngắt quãng): Gộp thành 1 track `lane` (`type=dut`) liên tục dọc tuyến từ gần ra xa, bật `occluded=1` khi bị che ≤ 5 frame.
  - `EC-03` (`c02`/`c10`, xe đỗ sát lề): `c02_ann2` loại dải xe máy đỗ cố định sát lề phải khỏi `drivable`, còn xe đang di chuyển che tạm thời thì kéo mượt qua (`occluded=1`).
  - `EC-04` (`c01`/`c10`, biển không thuộc QCVN 41 / quay lưng): Chỉ gán biển QCVN 41 thấy mặt trước rõ và cao `>= 8 px`; bỏ banner/biển tên ngõ.
  - `EC-05` (`c03 f00–f04`, `traffic_sign`): Đã thêm track `#21` (`cam`, `f00..f01`, `outside=1` tại `f02`).
  - `EC-06` (`c03 f00–f19`, `lane`): Đã vẽ tay bổ sung track `#20` (`lien/vang`, `f00..f19`).
  - `EC-07` (`c03`, `traffic_light` & `drivable`): Đã xoá hộp đếm ngược `#8` và kéo thẳng `drivable` `#0` phủ qua 3 xe máy (`occluded=1`).
- **Nháp Form số 2 của B (chọn bất đồng `B–C` lớn nhất trên `c01`/`c02` để gửi E sau khi D kiểm `QCD-26`):**
  - **Bằng chứng:** `c02` (Chùa Láng, `f00–f19`, `drivable`) & `c01` (`f00–f19`, `drivable` / `lane`). *(Ảnh cắt làm mờ biển số/mặt người cần D kiểm `QCD-26` trước khi gửi Form).*
  - **Quy tắc v0 và bất đồng:** Mục 1 `guideline_v0.md` quy định không gán xe và *"giữ nguyên nhãn phần tử đường đó và bật cờ `occluded`"*, nhưng chưa nêu rõ trên hẻm 2 chiều không dải phân cách (`c02`) thì `drivable` khoanh **toàn mặt đường giữa 2 lề** (cách của B, `F1=0.000`) hay **chỉ khoanh nửa đường bên phải vạch tim** (cách của C), và có tính phần dưới xe đỗ sát lề hay không; đồng thời ở `c01`, B không khoét lỗ quanh xe ô tô (phủ qua + `occluded=1`) và gán vạch tim là `dut`, còn C khoét quanh xe và gán `lien`.
  - **Quy tắc đề xuất:** Trên đường không có dải phân cách cứng giữa 2 chiều, `drivable` khoanh **toàn bộ mặt đường lưu thông được giữa hai `road_curb`** (loại trừ phần xe đỗ cố định thành hàng sát lề), **không khoét lỗ** quanh xe đang chạy/đứng chờ ngắn hạn mà kéo thẳng polygon qua và bật `occluded=1`. Kiểm lại bằng cách rà `20` frame trên CVAT không thấy vết khoét chữ V và đo lại `iaa_video.py` lớp `drivable`.
  - **Ảnh hưởng:** Tối thiểu `2` track `drivable` ở clip chung (`c01`, `c02`) + các clip `c08`, `c10` ở vòng 2 nếu coach duyệt.

---

### Các phần việc T5–T7 B đã làm trước xong (không phải đợi)

- **Ảnh bằng chứng đã che mờ (`QCD-26`):** [form2_b_c02_f00_blur.jpg](../../reports/evidence/form2_b_c02_f00_blur.jpg), [form2_b_c01_f00_blur.jpg](../../reports/evidence/form2_b_c01_f00_blur.jpg) (tạo qua [code/prelabel/make_form2_evidence.py](../../code/prelabel/make_form2_evidence.py)).
- **Bản Form #2 hoàn chỉnh & lệnh T6:** [docs/planning/b_form2_and_t6_prep.md](b_form2_and_t6_prep.md).
- **Báo cáo kiểm lô `QCD-25..27` (`200` frame):** [reports/qcd_audit_b.md](../../reports/qcd_audit_b.md).
- **Script tổng hợp phiếu QC 2 (T6):** [code/qc2_summary.py](../../code/qc2_summary.py).
- **Khung [decision.md](../../decision.md) & Slide 5 ([present_template.md](../../present/present_template.md) / [present_template.html](../../present/present_template.html)):** đã điền sẵn số liệu dữ liệu/QCD và bài học v0, giữ `[Chờ T6]` cho các ô phụ thuộc D/A/E.
