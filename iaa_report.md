# Báo cáo đo mức đồng thuận – IAA (`iaa_report.md`)

- **Nhóm:** `vtv24` (`teamA`)
- **2 Overlap clip:**
  - `c01`: Giao lộ có đèn (`Hoàng Diệu, Hà Nội` — `ann1` = A, `ann2` = B, `ann3` = C)
  - `c02`: Hẻm–vạch mờ (`Chùa Láng, Hà Nội` — `ann1` = A, `ann2` = B, `ann3` = C)
- **Phương pháp đo:** Chạy `iaa_video.py` (từ nhánh `origin/feat/role-a-prelabel-and-code` của A) trên đủ 20 frame × 2 clip.

> [!IMPORTANT]
> **A bị bỏ qua ở Round 1** (quyết định của Reviewer D trong [review_D_round1.md](docs/review/review_D_round1.md)): nhánh của A chỉ có file **pre-label** `c01–c04`, không có bản gán tay `ann1`. Vì vậy **`v0` chỉ có 1 cặp `B–C`**, không có `A–B`, `A–C`. **`v1` đo lại `B–C`** sau khi B và C sửa xong theo [guideline_v1.pdf](guideline_v1.pdf) (`R1`, `R2`).

---

## Trạng thái thu thập XML Round 1 trong `cvat_export/v0/` (Vai E — Bùi Thảo Linh, `2A202603093` đối chiếu · cập nhật 04/12/2026)

- **Đã gom (`10` XML gán tay):**
  - `B` (`origin/feat/role-b-annotations-v0`): `teamA_c01_ann2.xml`, `teamA_c02_ann2.xml`, `teamA_c05_ann2.xml`, `teamA_c06_ann2.xml`
  - `C` (**bản của `vietanhngx`**, `origin/feat/role-c-annotations-v0` `98f4ef0`): `teamA_c01_ann3.xml`, `teamA_c02_ann3.xml`, `teamA_c07.xml`, `teamA_c08.xml`
  - `D` (`origin/feat/role-d-annotations-v0` `b856519`): `vtv24_c09_annD.xml`
  - `E`: `vtv24_c10_ann5.xml` *(đổi tên từ `teamA_c10_ann5.xml` theo `QCD-27`)*
- **Không có bản gán tay (A bỏ qua):** `c01_ann1`, `c02_ann1`, `c03`, `c04`. `c03` chỉ có bản B sửa pre-label ở Task 2 (`cvat_export/prelabel/teamA_c03_edited_b.xml`); **`c04` chưa có nhãn người gán nào** (chỉ `cvat_export/prelabel/vtv24_c04_prelabel.xml`).
- **Tên file chưa đúng `QCD-27` (`vtv24_cNN_annN.xml`):** `8` file của B, C còn tiền tố `teamA_` (C thiếu cả `_ann3` ở `c07`, `c08`); file của D dùng `annD` thay vì số (`ann4`).
- **Kết quả `python code/check_tracks.py` (cảnh báo `QCV-23`, nhảy > 10 px):**
  - **0 cảnh báo:** 4 file của B và `teamA_c02_ann3.xml` của C.
  - `teamA_c01_ann3.xml` (C): `2` dòng (`drivable` track 2, f17–f18).
  - `teamA_c07.xml` (C): `16` dòng (`road_curb` track 1/2/5, `drivable` track 4).
  - `teamA_c08.xml` (C): `8` dòng (`drivable` track 4).
  - `vtv24_c09_annD.xml` (D): **`41` dòng** — `drivable` track 2 có `18` dòng (accel tới `150.4 px` ở f06), `lane` track 9/10 `8` dòng, `road_curb` track 0/1 `5` dòng, `crosswalk` `6`, `road_arrow` `2`, `traffic_sign` `2`.
  - `vtv24_c10_ann5.xml` (E): `1` dòng (`traffic_sign` track 6, f05, biển cầu vượt sắp rời mép trên).

---

## Phần 1 · Đồng thuận `v0` (Task 4 · D + E phụ trách)

| Clip | Cặp | F1 chung | F1 theo lớp (`drivable / lane / road_curb / traffic_light / traffic_sign`) | Lệch đường vạch (px) | Cohen's kappa (thuộc tính) | ID switch | Flicker |
| --- | --- | ---: | --- | ---: | ---: | ---: | --- |
| `c01` | `A–B` | Bỏ qua — A không có `ann1` | — | — | — | — | — |
| `c01` | `A–C` | Bỏ qua — A không có `ann1` | — | — | — | — | — |
| `c01` | **`B–C`** | **`0.291`** | `drivable=0.000 / lane=0.367 / road_curb=0.000 / light=0.192 / sign=0.455` | **`11.13`** | **`0.596`** | **`1`** | `0 / 0` |
| `c02` | `A–B` | Bỏ qua — A không có `ann1` | — | — | — | — | — |
| `c02` | `A–C` | Bỏ qua — A không có `ann1` | — | — | — | — | — |
| `c02` | **`B–C`** | **`0.500`** | `drivable=0.000 / lane=0.000 / road_curb=1.000` | **`14.59`** | `—` (không có thuộc tính chung để so) | **`0`** | `0 / 0` |
| **Trung bình `v0`** | **Chỉ cặp `B–C`** (2 clip) | **`0.396`** | `drivable=0.000` ở cả 2 clip | **`12.86`** | **`0.596`** (chỉ `c01`) | **`1`** (tổng) | `0 / 0` |

- **Đã điền tab *"Bảng đồng thuận"* trên Google Sheet lớp:** **Chưa** — cần điền dòng `B–C` của `c01`, `c02` (ghi chú "A bỏ qua, chỉ có pre-label").
- **Kiểm tra cảnh báo `F1 > 0,95`:** Không (`B–C` đạt `0.291` và `0.500`, phản ánh bất đồng thật về quy tắc).

### 1.2. Các chỗ đồng thuận thấp nhất quan sát được ở cặp `B–C` (dữ liệu cho Task 5)

1. **`drivable` trên `c02` (`F1=0.000`, `IoU TB=0.372`) & `c01` (`F1=0.000`, `IoU TB=0.476`):** B khoanh toàn mặt đường giữa 2 lề (diện tích TB `166 281 px²` ở `c01`), C chỉ khoanh làn đang chạy (`82 820 px²`, bằng `0.498×` B; `c02` bằng `0.589×`). B còn bật `occluded=1` ở `20/20` shape mỗi clip, C `0/20`. → Đã chốt bằng **`R1`, `R2`** trong `guideline_v1` (`EC-09`, `EC-03`).
2. **`lane` trên `c01` (`F1=0.367`, `lane.type kappa=0.000`) & `c02` (`F1=0.000`, lệch `14.59 px`):** Trên `c01`, B gán `type=dut` còn C gán `type=lien`; trên `c02` vạch giữa mờ nên 2 người bám vị trí/độ dài khác nhau. B đã sửa `type=lien` theo review D. Theo R2 cập nhật, vạch sơn không làm ranh giới `drivable`.
3. **`traffic_sign` (`F1=0.455`, `group kappa=0.000`) & `traffic_light` (`F1=0.192`) trên `c01`:** B tách 5 track biển có `outside=1` khi vào/ra khung và 2 cụm đèn, C giữ 3 track biển suốt 20 frame và 1 cụm đèn chính (`color kappa=1.000`). **Ghi chú:** `group kappa=0.000` ở `c01` **không** phản ánh bất đồng về nhóm biển mà do script ghép nhầm 2 biển khác nhau giữa B và C (xem `EC-04`). → Vẫn mở (`EC-04`).

---

## Phần 2 · Đồng thuận `v1` và so sánh `v0 → v1` (Task 6 · A phụ trách đo)

*(Đo lại **cặp `B–C`** trên cùng `c01`, `c02`, cùng chỉ số, sau khi **B sửa `ann2`** và **C sửa `ann3`** theo `guideline_v1.pdf` — phân công theo [handoff_round1.md](docs/review/handoff_round1.md). Cặp có A không đo vì A không có `ann1`.)*

| Clip | Cặp | F1 `v0 → v1` | Lệch vạch px `v0 → v1` | Kappa `v0 → v1` | ID switch `v0 → v1` | Flicker `v0 → v1` |
| --- | --- | --- | --- | --- | --- | --- |
| `c01` | `B–C` | `0.291 → 0.509` | `11.13 → 14.71` | `0.596 → 0.870` | `1 → 1` | `0/0 → 0/0` |
| `c02` | `B–C` | `0.500 → 0.738` | `14.59 → 14.59` | `— → —` | `0 → 0` | `0/0 → 0/0` |
| **Trung bình** | **`B–C`** | `0.396 → 0.624` | `12.86 → 14.65` | `0.596 → 0.870` | `1 → 1` | `0/0 → 0/0` |

**F1 theo lớp, cặp `B–C`, `v0 → v1`:**

| Lớp | `c01` | `c02` |
| --- | --- | --- |
| `drivable` | `0.000 → 1.000` | `0.000 → 0.950` |
| `road_curb` | `0.000 → 1.000` | `1.000 → 1.000` |
| `lane` | `0.367 → 0.275` | `0.000 → 0.000` |
| `traffic_light` | `0.192 → 0.231` | — |
| `traffic_sign` | `0.455 → 0.455` | — |

Kappa thuộc tính `v1` (c01): `lane.type` `0.000 → 1.000`, `lane.color` `1.000`, `traffic_light.color` `1.000`, `traffic_sign.group` `0.000` (ghép nhầm 2 biển khác nhau, `EC-04`).

**So với team-gold (`cvat_export/team-gold/`):**

| Clip | B (`ann2`) vs gold | C (`ann3`) vs gold |
| --- | --- | --- |
| `c01` | F1 `0.632`, kappa `0.922`, ID switch `1` | F1 `0.917`, kappa `1.000` |
| `c02` | F1 `0.750` | F1 `0.988` |

- **Team-gold do Reviewer D chốt:**
  - `c01`: nền là `ann3` của C, gồm `lane`, `road_curb`, đèn và biển. `drivable` lấy từ `ann2` của B (bản D đã sửa trên CVAT, đúng R2). Thêm 3 khung chỉ B có: 1 đèn, 2 biển, là các vật khác với khung của C.
  - `c02`: dùng `ann3` của C, bỏ keyframe `drivable` cũ ở f10 (sót từ v0, chỉ phủ nửa đường) để CVAT nội suy lại.
- **Lưu ý:** gold dựng chủ yếu từ bài C, nên C vs gold cao là đương nhiên. Ở `c02` có cảnh báo `F1 > 0,95` vì lý do này, không phải do sao chép bài.
- **File đo:**
  - B: `cvat_export/v1/vtv24_c01_ann2.xml` (export từ CVAT sau khi D sửa) và `vtv24_c02_ann2.xml`.
  - C: `cvat_export/v1/vtv24_c01_ann3.xml`, `vtv24_c02_ann3.xml` (nhánh `feat/role-c-annotations-v1`).
  - Lệnh: `python code/iaa_video.py --pair B C <B.xml> <C.xml> --gold <clip> <gold.xml> <B.xml> <C.xml>`. Script lấy từ nhánh A, cho đúng lại số v0.

### Giải thích nguyên nhân thay đổi `v0 → v1`

- **`drivable` từ `0.000` lên `1.000` (c01) và `0.950` (c02):** đây là thay đổi lớn nhất. Nguyên nhân là R1 (B tắt `occluded`, `0%` shape còn bật) và R2 (cả hai cùng phủ mặt đường tới mép, vòng tránh xe).
- **`road_curb` c01 từ `0.000` lên `1.000`:** C bổ sung bó vỉa trái (`EC-08`). Đây là sửa lỗi gán thiếu (loại A), không phải do guideline đổi.
- **`lane.type` kappa từ `0` lên `1`:** B sửa vạch phải thành `lien` (`EC-02`, loại A).
- **Chưa cải thiện:**
  - `lane`: c01 `0.275`, c02 `0.000`. Vị trí vạch hai người vẫn lệch khoảng `14,6 px`, trên ngưỡng `10 px`. Vạch trái c01 của B nằm gần như trùng `road_curb`, còn của C nằm đúng vạch sơn.
  - `traffic_light` / `traffic_sign`: B tách track theo lúc vào / ra khung, C giữ suốt 20 frame. Guideline v1 chưa có quy tắc rõ cho phần này.
- **Phần tăng F1 chung (`0,396 → 0,624`)** chủ yếu nhờ R1 / R2 và việc sửa lỗi gán sai, không nhờ quy tắc vạch hay biển.
