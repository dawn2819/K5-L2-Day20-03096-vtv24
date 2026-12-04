# Báo cáo đo mức đồng thuận – IAA (`iaa_report.md`)

- **Nhóm (`teamX`):** `[Điền mã nhóm]`
- **2 Overlap clip:**
  - `c01`: `[Loại cảnh, VD: giao lộ có đèn]` (`ann1` = A, `ann2` = B, `ann3` = C)
  - `c02`: `[Loại cảnh, VD: hẻm–vạch mờ / xe máy che nhiều]` (`ann1` = A, `ann2` = B, `ann3` = C)
- **Phương pháp đo:** `[Chạy code Python trong code/ trên đủ 20 frame × 2 clip | Hoặc tính tay trên 10 frame cách đều (5 frame/clip): ghi rõ frame đã lấy]`

---

## Phần 1 · Đồng thuận `v0` (Task 4 · 11:05–11:20 · D + E phụ trách)

### 1.1. Bảng tổng hợp theo từng cặp (`A–B`, `A–C`, `B–C`)

| Clip | Cặp | F1 chung | F1 theo lớp (`[lớp 1 / lớp 2 / ...]`) | Lệch đường vạch (px) | Cohen's kappa (thuộc tính) | ID switch | Flicker |
| --- | --- | --- | --- | --- | --- | --- | --- |
| `c01` | `A–B` | `[ ]` | `[ ]` | `[ ]` | `[ ]` | `[ ]` | `[ ]` |
| `c01` | `A–C` | `[ ]` | `[ ]` | `[ ]` | `[ ]` | `[ ]` | `[ ]` |
| `c01` | `B–C` | `[ ]` | `[ ]` | `[ ]` | `[ ]` | `[ ]` | `[ ]` |
| `c02` | `A–B` | `[ ]` | `[ ]` | `[ ]` | `[ ]` | `[ ]` | `[ ]` |
| `c02` | `A–C` | `[ ]` | `[ ]` | `[ ]` | `[ ]` | `[ ]` | `[ ]` |
| `c02` | `B–C` | `[ ]` | `[ ]` | `[ ]` | `[ ]` | `[ ]` | `[ ]` |
| **Trung bình `v0`** | **Cả 3 cặp** | **`[ ]`** | **`[ ]`** | **`[ ]`** | **`[ ]`** | **`[ ]`** | **`[ ]`** |

- **Đã điền tab *"Bảng đồng thuận"* trên Google Sheet lớp:** `[Chưa / Rồi — kèm loại cảnh của c01, c02]`
- **Kiểm tra cảnh báo `F1 > 0,95`:** `[Có / Không — xác nhận mỗi người đã sửa ≥ 2 chỗ pre-label và ngồi tách nhau]`

### 1.2. Ba chỗ đồng thuận thấp nhất (A, B, C cùng chọn để xử lý ở Task 5)

1. **Điểm 1 (`[c01/c02]`, frame `[fNN]`, lớp `[...]`):** `[Chỉ số đo được và mô tả điểm bất đồng]`
2. **Điểm 2 (`[c01/c02]`, frame `[fNN]`, lớp `[...]`):** `[Chỉ số đo được và mô tả điểm bất đồng]`
3. **Điểm 3 (`[c01/c02]`, frame `[fNN]`, lớp `[...]`):** `[Chỉ số đo được và mô tả điểm bất đồng]`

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

- `[Chỉ số nào tăng/giảm rõ nhất? Gắn với mã form nào đã duyệt? Lớp/thuộc tính nào vẫn còn thấp và vì sao?]`
