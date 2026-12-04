# Báo cáo đo mức đồng thuận – IAA (`iaa_report.md`)

- **Nhóm:** `vtv24` (`teamA`)
- **2 Overlap clip:**
  - `c01`: Giao lộ có đèn (`Hoàng Diệu, Hà Nội` — `ann1` = A, `ann2` = B, `ann3` = C)
  - `c02`: Hẻm–vạch mờ (`Chùa Láng, Hà Nội` — `ann1` = A, `ann2` = B, `ann3` = C)
- **Phương pháp đo:** Chạy `iaa_video.py` (từ nhánh `origin/feat/role-a-prelabel-and-code` của A) trên đủ 20 frame × 2 clip.

---

## Trạng thái thu thập XML Round 1 trong `cvat_export/v0/` (Vai E đối chiếu)

- **Đã gom được (`9/14` XML):**
  - `B` (`origin/feat/role-b-annotations-v0` `ecb2e27`): `teamA_c01_ann2.xml`, `teamA_c02_ann2.xml`, `teamA_c05_ann2.xml`, `teamA_c06_ann2.xml`
  - `C` (**bản của `vietanhngx`** trên `origin/feat/role-c-annotations-v0` `98f4ef0`, *không dùng bản cũ của `dawn2819`*): `teamA_c01_ann3.xml`, `teamA_c02_ann3.xml`, `teamA_c07.xml`, `teamA_c08.xml`
  - `E` (`origin/feat/role-e-guideline-v0` `8f3f59a`): `teamA_c10_ann5.xml`
- **Còn thiếu (`5/14` XML):**
  - `A`: `c01_ann1`, `c02_ann1` (cần gấp để D tính đủ 3 cặp IAA `v0`), `c03`, `c04`
  - `D`: `c09`
- **Kết quả kiểm `python code/check_tracks.py --all` trên `9` XML đã gom:**
  - **0 lỗi (`QCV-21..24`):** toàn bộ 4 file của B (`c01_ann2`, `c02_ann2`, `c05_ann2`, `c06_ann2`) và `teamA_c02_ann3.xml` của C (`vietanhngx`).
  - **Cảnh báo `QCV-23` gia tốc hình học:**
    - `teamA_c01_ann3.xml` (`vietanhngx`): `2` dòng trên `drivable` track 2 (`accel=11.0px` f17, `11.6px` f18).
    - `teamA_c07.xml` (`vietanhngx`): `16` dòng (`road_curb` track 1/2/5 và `drivable` track 4).
    - `teamA_c08.xml` (`vietanhngx`): `8` dòng (`drivable` track 4).
    - `teamA_c10_ann5.xml` (E): `1` dòng trên `traffic_sign` cầu vượt (`4.75m`, track 6, f5 ngay trước khi rời mép trên — mọi đường/làn/lề đường `0..5` đều `0` lỗi).

---

## Phần 1 · Đồng thuận `v0` (Task 4 · 11:05–11:20 · D + E phụ trách)

*(Đã đo được cặp **`B–C`** từ `ann2` của B và `ann3` của `vietanhngx`; các cặp `A–B`, `A–C` chờ A nộp `ann1`)*

| Clip | Cặp | F1 chung | F1 theo lớp (`drivable / lane / road_curb / traffic_light / traffic_sign`) | Lệch đường vạch (px) | Cohen's kappa (thuộc tính) | ID switch | Flicker |
| --- | --- | ---: | --- | ---: | ---: | ---: | --- |
| `c01` | `A–B` | `[Chờ ann1]` | `[ ]` | `[ ]` | `[ ]` | `[ ]` | `[ ]` |
| `c01` | `A–C` | `[Chờ ann1]` | `[ ]` | `[ ]` | `[ ]` | `[ ]` | `[ ]` |
| `c01` | **`B–C`** | **`0.291`** | `drivable=0.000 / lane=0.367 / road_curb=0.000 / light=0.192 / sign=0.455` | **`11.13`** | **`0.596`** | **`1`** | `0 / 0` |
| `c02` | `A–B` | `[Chờ ann1]` | `[ ]` | `[ ]` | `[ ]` | `[ ]` | `[ ]` |
| `c02` | `A–C` | `[Chờ ann1]` | `[ ]` | `[ ]` | `[ ]` | `[ ]` | `[ ]` |
| `c02` | **`B–C`** | **`0.500`** | `drivable=0.000 / lane=0.000 / road_curb=1.000` | **`14.59`** | `—` | **`0`** | `0 / 0` |
| **Trung bình `v0`** | **Cả 3 cặp** | **`[Chờ A]`** | **`[ ]`** | **`[ ]`** | **`[ ]`** | **`[ ]`** | **`[ ]`** |

- **Đã điền tab *"Bảng đồng thuận"* trên Google Sheet lớp:** `[Chưa — chờ đủ A–B, A–C từ A/D]`
- **Kiểm tra cảnh báo `F1 > 0,95`:** Không (`B–C` đạt `0.291` và `0.500`, phản ánh bất đồng thật về quy tắc).

### 1.2. Các chỗ đồng thuận thấp nhất quan sát được ở cặp `B–C` (dữ liệu cho Task 5)

1. **`drivable` trên `c02` (`F1=0.000`, `IoU TB=0.372`) & `c01` (`F1=0.000`, `IoU TB=0.476`):** Trên đường 2 chiều không dải phân cách (`c02`), B khoanh toàn mặt đường giữa 2 lề (trừ dải xe máy đỗ sát lề phải), còn C chỉ khoanh nửa đường bên phải vạch tim; trên `c01`, B phủ thẳng qua xe ô tô (`occluded=1`) còn C khoét lỗ quanh xe và không gán `road_curb` (`F1=0.000`).
2. **`lane` trên `c01` (`F1=0.367`, `lane.type kappa=0.000`) & `c02` (`F1=0.000`, lệch `14.59 px`):** Trên `c01`, B gán `type=dut` còn C gán `type=lien`; trên `c02` vạch giữa mờ nên 2 người bám vị trí/độ dài khác nhau.
3. **`traffic_sign` (`F1=0.455`, `group kappa=0.000`) & `traffic_light` (`F1=0.192`) trên `c01`:** B tách 5 track biển có `outside=1` khi vào/ra khung và 2 cụm đèn, trong khi C giữ 3 track biển suốt 20 frame và 1 cụm đèn chính (`color kappa=1.000`).

---

## Phần 2 · Đồng thuận `v1` và so sánh `v0 → v1` (Task 6 · 11:50–12:10 · A phụ trách)

*(Đo lại trên cùng 2 overlap clip `c01`, `c02` với cùng chỉ số sau khi D sửa `ann1`, E sửa `ann2`, C sửa `ann3` theo `guideline_v1.pdf`)*

| Clip | Cặp | F1 `v0 → v1` | Lệch vạch px `v0 → v1` | Kappa `v0 → v1` | ID switch `v0 → v1` | Flicker `v0 → v1` |
| --- | --- | --- | --- | --- | --- | --- |
| `c01` | `A–B` | `[ ] → [ ]` | `[ ] → [ ]` | `[ ] → [ ]` | `[ ] → [ ]` | `[ ] → [ ]` |
| `c01` | `A–C` | `[ ] → [ ]` | `[ ] → [ ]` | `[ ] → [ ]` | `[ ] → [ ]` | `[ ] → [ ]` |
| `c01` | `B–C` | `0.291 → [ ]` | `11.13 → [ ]` | `0.596 → [ ]` | `1 → [ ]` | `0/0 → [ ]` |
| `c02` | `A–B` | `[ ] → [ ]` | `[ ] → [ ]` | `[ ] → [ ]` | `[ ] → [ ]` | `[ ] → [ ]` |
| `c02` | `A–C` | `[ ] → [ ]` | `[ ] → [ ]` | `[ ] → [ ]` | `[ ] → [ ]` | `[ ] → [ ]` |
| `c02` | `B–C` | `0.500 → [ ]` | `14.59 → [ ]` | `— → [ ]` | `0 → [ ]` | `0/0 → [ ]` |
| **Trung bình nhóm** | **Cả 3 cặp** | **`[ ] → [ ]`** | **`[ ] → [ ]`** | **`[ ] → [ ]`** | **`[ ] → [ ]`** | **`[ ] → [ ]`** |

### Giải thích nguyên nhân thay đổi `v0 → v1`

- `[Điền sau Task 6]`
