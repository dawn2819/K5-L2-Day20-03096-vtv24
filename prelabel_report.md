# Báo cáo đánh giá Pre-label (`prelabel_report.md`)

- **Nhóm (`teamX`):** `[Điền mã nhóm]`
- **Clip thử (Task 2 · 10:20–10:35):** `c03` (`20` frame) — *(Nếu dùng model nhẹ hơn hoặc gán tay vì lỗi kỹ thuật, ghi rõ bên dưới)*
- **Phụ trách tổng hợp:** E (nhận model/lớp từ A; đếm track 1–5 từ B; đếm ID switch & 3 chỗ bỏ sót từ C; đếm track 6–10 từ D)

---

## 1. Model thực chạy & phạm vi áp dụng

| Lớp nhãn (Road v2.0) | Model thực chạy | Gán cho lớp nào | Ghi chú / Lỗi kỹ thuật (nếu chuyển sang CPU hoặc gán tay) |
| --- | --- | --- | --- |
| `[VD: lane, drivable]` | `[VD: YOLOP / SegFormer / Gán tay]` | `[...]` | `[...]` |
| `[VD: traffic_light, traffic_sign]` | `[VD: YOLO11n-COCO / ...]` | `[...]` | `[...]` |

---

## 2. Kết quả kiểm tra trên 10 track đầu của clip `c03`

- **Mẫu số track máy đã kiểm (giữ + sửa + xoá):** `[N]` track *(B đếm track `1–5`, D đếm track `6–10`)*
- **Số lần ID switch trước khi sửa (C đếm qua 20 frame):** `[N]` lần

| Hạng mục | Số track | Tỉ lệ trên tổng track máy kiểm (`N = ...`) | Ghi chú |
| --- | --- | --- | --- |
| **Giữ (`accept`)** | `[ ]` | `[ ]%` | Đúng, không cần sửa |
| **Sửa (`edit`)** | `[ ]` | `[ ]%` | Cần chỉnh hình vẽ hoặc thuộc tính |
| **Xoá (`delete`)** | `[ ]` | `[ ]%` | Sai hoặc không thuộc lớp đã chọn |
| **Bỏ sót (`missed`)** | `[ ]` | *(tính riêng — track người phải vẽ thêm)* | Model không nhận ra |

---

## 3. Ba vị trí model bỏ sót tiêu biểu (đồng thời ghi vào `edge_cases.csv`)

1. **Vị trí 1 (`c03`, frame `[fNN]`, lớp `[...]`):** `[Mô tả vật bị bỏ sót và lý do cảnh Việt Nam, VD: xe máy che / biển Việt Nam]`
2. **Vị trí 2 (`c03`, frame `[fNN]`, lớp `[...]`):** `[Mô tả]`
3. **Vị trí 3 (`c03`, frame `[fNN]`, lớp `[...]`):** `[Mô tả]`

---

## 4. Quyết định chốt dùng pre-label cho Round 1 (thông báo trước 10:35)

- **Chốt dùng pre-label cho các lớp:** `[...]` — **Không dùng / gán tay cho các lớp:** `[...]`
- **Lý do (2 dòng dựa trên số liệu ở mục 2 & 3):**
  1. `[Dòng 1: trích tỉ lệ giữ/sửa/xoá trên N track và số ID switch...]`
  2. `[Dòng 2: trích các lỗi bỏ sót đặc thù trên cảnh Việt Nam và phương án sửa ở keyframe + nội suy...]`
