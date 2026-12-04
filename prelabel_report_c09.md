# Báo cáo Pre-label – clip `c09` (người D)

- **Nhóm:** `vtv24` · **Clip:** `c09` (Cầu Giấy, 20 frame, `sources.csv`) · **Guideline:** v0
- **Phạm vi:** đây là clip riêng của D, **không phải** clip thử `c03` của Task 2 (xem `prelabel_report.md`). Báo cáo này dùng làm số liệu tham khảo.
- **Bản so sánh:**
  - Pre-label: `cvat_export/prelabel/vtv24_c09_prelabel_claude.xml` (CVAT task 20)
  - Bản D đã sửa: `cvat_export/v0/vtv24_c09_annD.xml` (CVAT task 19)

---

## 1. Model thực chạy & phạm vi áp dụng

| Lớp nhãn | Cách tạo pre-label | Ghi chú |
| --- | --- | --- |
| `road_curb`, `lane`, `traffic_sign` | **Claude (LLM có thị giác)** đọc toạ độ trên 5 keyframe (f00, f04, f09, f14, f19), CVAT nội suy phần giữa; biển được ôm lại theo màu biển trên từng frame | **Không phải model chạy tự động.** Mỗi lần chạy có thể cho kết quả khác |
| `drivable` | SegFormer-B2 (Cityscapes) lấy lớp `road`, trừ xe / người (đệm 5 px), giới hạn giữa hai mép đường | Chạy CPU, mỗi frame một keyframe |
| `crosswalk`, `stop_line`, `road_arrow`, `road_text`, `traffic_light` | Không pre-label | |

Đã thử trước đó và bỏ: `cvat-autolabel` (YOLOP + YOLO-World + SegFormer, CVAT task 18). Bộ này cho 118 nhãn lẻ, ghép lại thành 31 track, trong đó 15 track chỉ có 1 frame.

---

## 2. Kết quả trên toàn bộ 10 track của pre-label

Mỗi track pre-label được ghép với track của D mà nó trùng nhiều frame nhất (biển và vùng: IoU ≥ 0,5; đường: lệch ≤ 10 px).

- **Mẫu:** 10 track pre-label, so với 14 track của bản D.
- **ID switch trước khi sửa:** **2**
  - Track tam giác bị tách làm hai track pre-label (#5 ở f04–f13, #8 ở f14–f19).
  - Một biển chỉ dẫn bị hai track pre-label thay nhau bám (#6, #9).

| Hạng mục | Số track | Tỉ lệ (N = 10) | Track |
| --- | --- | --- | --- |
| **Giữ** | 4 | 40% | `drivable` (IoU 1,00), mép đường phải (lệch 0 px), biển P (IoU 1,00), biển "3m" (IoU 1,00) |
| **Sửa** | 4 | 40% | Mép đường trái (lệch TB 10 px) · biển tam giác #5 và #8 (nhảy sang biển khác, phải tách lại) · biển #9 (D tách làm hai biển, đổi nhóm `chi_dan` → `cam`) |
| **Xoá** | 2 | 20% | Vạch làn đứt #2 (D không giữ, thay bằng 2 vạch liền) · biển #6 (chỉ khớp 2/11 frame) |
| **Bỏ sót** | 7 | *(tính riêng)* | 2 `lane` liền, 2 `crosswalk`, 1 `road_arrow`, 2 `traffic_sign` nhóm `cam` / `chi_dan` |

**Ghép theo từng frame (IoU ≥ 0,5):**

| Lớp | TP | FP | FN | Precision | Recall | F1 |
| --- | --- | --- | --- | --- | --- | --- |
| `drivable` | 20 | 0 | 0 | 1,00 | 1,00 | 1,00 |
| `road_curb` | 31 | 9 | 9 | 0,78 | 0,78 | 0,78 |
| `traffic_sign` | 54 | 15 | 23 | 0,78 | 0,70 | 0,74 |
| `lane` | 0 | 6 | 40 | 0,00 | 0,00 | 0,00 |
| `crosswalk` | 0 | 0 | 32 | – | 0,00 | 0,00 |
| `road_arrow` | 0 | 0 | 4 | – | 0,00 | 0,00 |
| **Tổng** | **105** | **30** | **108** | **0,78** | **0,49** | **0,60** |

Trong 54 biển khớp hình, có **9** biển sai thuộc tính `group`: pre-label gán `chi_dan` hoặc `nguy_hiem`, D sửa thành `cam`.

---

## 3. Ba chỗ pre-label bỏ sót tiêu biểu (chuyển vào `edge_cases.csv`)

1. **`c09`, f00–f19, `crosswalk`:** 2 vạch qua đường (32 lần xuất hiện) đều bị bỏ. Vạch ở xa, mờ và bị xe máy che, nên lúc pre-label đã cố ý không gán.
2. **`c09`, f00–f19, `lane`:** 2 vạch làn **liền** bị bỏ sót suốt clip. Pre-label lại vẽ 1 vạch **đứt** ở f09–f14, và D đã xoá vạch này. Mặt đường dưới cầu metro bị bóng che nên vạch rất mờ.
3. **`c09`, f05–f19, `traffic_sign` nhóm `cam`:** biển cấm nằm trong cụm biển nhỏ bên phải bị nhầm thành biển tam giác `nguy_hiem`, hoặc bị gộp với biển xanh bên cạnh. Biển chỉ rộng 15–30 px. Đây cũng là nguồn của 2 lần ID switch.

Ngoài ra còn `road_arrow` ở f15–f18 không được pre-label.

---

## 4. Kết luận cho clip `c09`

- **Nên dùng pre-label cho:** `drivable`, biển lớn / gần (biển P, biển "3m"), mép đường. Hai track `drivable` và mép đường phải được giữ nguyên 100%. Hai biển lớn đạt IoU 1,00.
- **Nên tự gán tay:** `lane`, `crosswalk`, `road_arrow`, và nhóm biển nhỏ ở xa. Các lớp vạch sơn đạt F1 0,00. Biển nhỏ có 2 ID switch và 9/54 biển sai nhóm.
- **Hạn chế khi đọc số liệu:**
  - Bản của D là bản sửa từ chính pre-label này, nên những phần "giữ" có xu hướng được để nguyên (thiên lệch neo theo pre-label).
  - Số liệu chỉ đo trên 1 clip ban ngày, không dùng để so với `c03`.
