# Bộ công cụ tự động hóa — Vai A (`vtv24`)

Tất cả script nằm trong `code/`, chạy hoàn toàn **offline** với venv GPU sẵn trên máy:

```powershell
$PY_GPU = "D:\VinAI\day18\K5-L2L3-Lab-Day18-DinhHongHai-03096-DomainGap-Augmentation\.venv\Scripts\python.exe"
$PY_CLIP = "D:\VinAI\day08\.venv\Scripts\python.exe"
```

---

## 1. Kiểm chứng công thức & Kiểm tra dữ liệu (`QCD-25`, `QCD-27`)

```powershell
& $PY_GPU code\test_metrics.py
& $PY_GPU code\check_dataset.py --frames ..\frames --sources ..\sources.csv --report reports\dataset_check.md
```

## 2. Pre-label video offline (`Task 2` & `Task 3`)

- Tạo text embedding cục bộ từ `mobileclip2_b.ts` (chỉ chạy 1 lần, đã chạy sẵn):
  ```powershell
  & $PY_CLIP code\build_yoloe_pe.py --out models\yoloe_road_pe.pt
  ```
- Chạy pre-label cho 4 clip của vai A (`c03`, `c01`, `c02`, `c04`) → XML `CVAT for video 1.1` + ảnh preview:
  ```powershell
  & $PY_GPU code\prelabel_video.py --frames ..\frames --clips c03 c01 c02 c04 --team vtv24 --out-dir prelabel_out
  ```
- **Cách nạp vào CVAT:** Mở Task của clip → `Actions` → `Upload annotations` → chọn định dạng **`CVAT 1.1`** → chọn file `prelabel_out/vtv24_<clip>_prelabel.xml`.

## 3. Đánh giá Pre-label trên `c03` (`Task 2` → `prelabel_report.md` & Slide 1)

Sau khi sửa tay `c03` trong CVAT và export `CVAT for video 1.1` ra `cvat_export\vtv24_c03_ann1.xml`:

```powershell
& $PY_GPU code\prelabel_eval.py --pre prelabel_out\vtv24_c03_prelabel.xml --edited cvat_export\vtv24_c03_ann1.xml --out reports\prelabel_eval_c03.md
```

## 4. Tự kiểm lỗi Track (`Task 3` & `Task 6` — `QCV-21..24`, `QC1-04/08/10`)

```powershell
& $PY_GPU code\check_tracks.py --xml cvat_export\vtv24_c01_ann1.xml cvat_export\vtv24_c02_ann1.xml cvat_export\vtv24_c03_ann1.xml cvat_export\vtv24_c04_ann1.xml
```

## 5. Đo đồng thuận IAA (`Task 4` v0 & `Task 6` v1 + `gold_compare`)

- **Đo đồng thuận 3 cặp (`A–B`, `A–C`, `B–C`) cho `c01` & `c02`:**
  ```powershell
  & $PY_GPU code\iaa_video.py --title "Báo cáo đồng thuận v0" `
    --clip c01 cvat_export\vtv24_c01_ann1.xml cvat_export\vtv24_c01_ann2.xml cvat_export\vtv24_c01_ann3.xml `
    --clip c02 cvat_export\vtv24_c02_ann1.xml cvat_export\vtv24_c02_ann2.xml cvat_export\vtv24_c02_ann3.xml `
    --out reports\iaa_v0.md --json reports\iaa_v0.json
  ```
- **So từng người với `team-gold` ở Task 6:**
  ```powershell
  & $PY_GPU code\iaa_video.py --title "So sánh với team-gold (Task 6)" `
    --gold c01 cvat_export\vtv24_c01_gold.xml cvat_export\vtv24_c01_ann1.xml cvat_export\vtv24_c01_ann2.xml cvat_export\vtv24_c01_ann3.xml `
    --gold c02 cvat_export\vtv24_c02_gold.xml cvat_export\vtv24_c02_ann1.xml cvat_export\vtv24_c02_ann2.xml cvat_export\vtv24_c02_ann3.xml `
    --out reports\gold_compare.md
  ```

## 6. Làm mờ mặt người & biển số xe trước khi đưa vào Form / Slide (`QCD-26`)

```powershell
& $PY_GPU code\blur_privacy.py --input ..\frames\c01\teamA_c01_001.jpg --out reports\evidence\c01_f00_blur.jpg
```

---

## Tóm tắt công thức để trả lời Coach khi vấn đáp

- **F1 theo lớp:** Khớp tham lam từ điểm cao xuống thấp theo từng frame và lớp: hộp/polygon khớp khi `IoU ≥ 0.5`; polyline khớp khi khoảng cách trung bình hai chiều `≤ 25 px`. `Precision = TP/(TP+FP)`, `Recall = TP/(TP+FN)`, `F1 = 2PR/(P+R)`.
- **Độ lệch đường vạch (px):** Lấy mẫu đều các điểm cách nhau `8 px` dọc theo 2 polyline `A` và `B`, tính trung bình hai chiều `0.5 * (mean(min_dist(A->B)) + mean(min_dist(B->A)))`. Đạt khi `≤ 5 px`.
- **Cohen's kappa:** Tính trên các cặp thuộc tính đã khớp: `κ = (p_o - p_e) / (1 - p_e)`, trong đó `p_o` là tỉ lệ khớp thực tế, `p_e = Σ P_A(c)·P_B(c)` là xác suất khớp ngẫu nhiên.
- **ID switch:** Đếm số lần ánh xạ cặp track `(id_A, id_B)` của cùng một vật thay đổi giữa các frame liên tiếp.
- **Flicker (`QCV-22`):** Đếm số lần thuộc tính trên một track đổi dạng `A → B → A` ở 3 frame liền kề.
