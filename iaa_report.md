# Báo cáo đo mức đồng thuận – IAA (`iaa_report.md`)

- **Nhóm:** `vtv24` (`teamA`)
- **2 Overlap clip:**
  - `c01`: Giao lộ có đèn (`Hoàng Diệu, Hà Nội` — `ann1` = A, `ann2` = B, `ann3` = C)
  - `c02`: Hẻm–vạch mờ (`Chùa Láng, Hà Nội` — `ann1` = A, `ann2` = B, `ann3` = C)
- **Phương pháp đo:** Chạy `iaa_video.py` (do A viết trên nhánh `origin/feat/role-a-prelabel-and-code`) trên đủ 20 frame × 2 clip khi có đủ `6` XML của `c01`, `c02`.

---

## Trạng thái thu thập XML Round 1 trong `cvat_export/v0/` (Vai E đối chiếu)

- **Đã nhận (`5` XML):**
  - `C`: `teamA_c01_ann3.xml`, `teamA_c02_ann3.xml`, `teamA_c07.xml`, `teamA_c08.xml`
  - `E`: `teamA_c10_ann5.xml`
- **Còn thiếu để đo đồng thuận `v0` & rà đủ Round 1 (`9` XML):**
  - `A`: `c01_ann1`, `c02_ann1` (ưu tiên cho IAA `v0`), `c03`, `c04` *(hiện trên nhánh A mới có `prelabel_out/vtv24_c01..c04_prelabel.xml`, chưa có bản sửa tay cuối)*
  - `B`: `c01_ann2`, `c02_ann2` (ưu tiên cho IAA `v0`), `c05`, `c06`
  - `D`: `c09`
- **Kết quả kiểm sơ bộ `python code/check_tracks.py --all` trên `5` XML đã có:**
  - `teamA_c10_ann5.xml` (E) & `teamA_c02_ann3.xml` (C): **0 lỗi**.
  - `teamA_c01_ann3.xml`, `teamA_c07.xml`, `teamA_c08.xml` (C): cảnh báo `QCV-23` gia tốc hình học lớn trên polygon `drivable` (do thay đổi số đỉnh/khung giữa các frame) và `traffic_sign` track 4 (`c07`), `road_curb` track 1 (`c08`).
- **Lưu ý kỹ thuật trước khi chạy `iaa_video.py`:** Đồng bộ tiền tố tên file (`teamA_` vs `vtv24_`) và đảm bảo `ann1`, `ann2`, `ann3` dùng cùng 1 bộ nhãn (`cvat_labels.json`) để tránh lệch tên thuộc tính khi tính `kappa`.

---

## Phần 1 · Đồng thuận `v0` (Task 4 · 11:05–11:20 · D + E phụ trách)

*(Chờ đủ `ann1` từ A và `ann2` từ B trên `c01`, `c02` để chạy đo thực tế — không điền số ước lượng)*

| Clip | Cặp | F1 chung | F1 theo lớp (`drivable / lane / road_curb / traffic_light / traffic_sign`) | Lệch đường vạch (px) | Cohen's kappa (thuộc tính) | ID switch | Flicker |
| --- | --- | --- | --- | --- | --- | --- | --- |
| `c01` | `A–B` | `[Chờ ann1, ann2]` | `[ ]` | `[ ]` | `[ ]` | `[ ]` | `[ ]` |
| `c01` | `A–C` | `[Chờ ann1]` | `[ ]` | `[ ]` | `[ ]` | `[ ]` | `[ ]` |
| `c01` | `B–C` | `[Chờ ann2]` | `[ ]` | `[ ]` | `[ ]` | `[ ]` | `[ ]` |
| `c02` | `A–B` | `[Chờ ann1, ann2]` | `[ ]` | `[ ]` | `[ ]` | `[ ]` | `[ ]` |
| `c02` | `A–C` | `[Chờ ann1]` | `[ ]` | `[ ]` | `[ ]` | `[ ]` | `[ ]` |
| `c02` | `B–C` | `[Chờ ann2]` | `[ ]` | `[ ]` | `[ ]` | `[ ]` | `[ ]` |
| **Trung bình `v0`** | **Cả 3 cặp** | **`[Chờ số liệu]`** | **`[ ]`** | **`[ ]`** | **`[ ]`** | **`[ ]`** | **`[ ]`** |

- **Đã điền tab *"Bảng đồng thuận"* trên Google Sheet lớp:** `[Chưa — chờ số đo từ D]`
- **Kiểm tra cảnh báo `F1 > 0,95`:** `[Chờ đo]`

### 1.2. Ba chỗ đồng thuận thấp nhất (A, B, C cùng chọn để xử lý ở Task 5)

1. **Điểm 1 (`[c01/c02]`, frame `[fNN]`, lớp `[...]`):** `[Chờ số đo v0]`
2. **Điểm 2 (`[c01/c02]`, frame `[fNN]`, lớp `[...]`):** `[Chờ số đo v0]`
3. **Điểm 3 (`[c01/c02]`, frame `[fNN]`, lớp `[...]`):** `[Chờ số đo v0]`

---

## Phần 2 · Đồng thuận `v1` và so sánh `v0 → v1` (Task 6 · 11:50–12:10 · A phụ trách)

*(Đo lại trên cùng 2 overlap clip `c01`, `c02` với cùng chỉ số sau khi D sửa `ann1`, E sửa `ann2`, C sửa `ann3` theo `guideline_v1.pdf`)*

| Clip | Cặp | F1 `v0 → v1` | Lệch vạch px `v0 → v1` | Kappa `v0 → v1` | ID switch `v0 → v1` | Flicker `v0 → v1` |
| --- | --- | --- | --- | --- | --- | --- |
| `c01` | `A–B` | `[ ] → [ ]` | `[ ] → [ ]` | `[ ] → [ ]` | `[ ] → [ ]` | `[ ] → [ ]` |
| `c01` | `A–C` | `[ ] → [ ]` | `[ ] → [ ]` | `[ ] → [ ]` | `[ ] → [ ]` | `[ ] → [ ]` |
| `c01` | `B–C` | `[ ] → [ ]` | `[ ] → [ ]` | `[ ] → [ ]` | `[ ] → [ ]` | `[ ] → [ ]` |
| `c02` | `A–B` | `[ ] → [ ]` | `[ ] → [ ]` | `[ ] → [ ]` | `[ ] → [ ]` | `[ ] → [ ]` |
| `c02` | `A–C` | `[ ] → [ ]` | `[ ] → [ ]` | `[ ] → [ ]` | `[ ] → [ ]` | `[ ] → [ ]` |
| `c02` | `B–C` | `[ ] → [ ]` | `[ ] → [ ]` | `[ ] → [ ]` | `[ ] → [ ]` | `[ ] → [ ]` |
| **Trung bình nhóm** | **Cả 3 cặp** | **`[ ] → [ ]`** | **`[ ] → [ ]`** | **`[ ] → [ ]`** | **`[ ] → [ ]`** | **`[ ] → [ ]`** |

### Giải thích nguyên nhân thay đổi `v0 → v1`

- `[Điền sau Task 6]`
