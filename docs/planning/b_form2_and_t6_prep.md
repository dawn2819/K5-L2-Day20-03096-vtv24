# Gói chuẩn bị sẵn cho B: Form số 2 (T5) & Lệnh chạy nhanh T6

- **Người phụ trách:** Vai **B** — Vũ Văn Đằng (`2A202603046`)
- **Mục tiêu:** Rút ngắn tối đa thời gian chờ ở T5 và T6 (mốc 12:10); các phần không cần đợi đồng đội đều đã chạy kiểm chứng trước.

---

## 1. Nội dung Form số 2 của B (sẵn sàng copy nộp E gửi Google Form ở T5)

| Trường trong Google Form | Nội dung B điền sẵn |
| --- | --- |
| **Người đề xuất** | B — Vũ Văn Đằng (`2A202603046`, nhóm `vtv24` / `teamA`) |
| **Mã ca (`case_id`) & Loại ca** | `EC-03` *(liên đới `EC-02`, `EC-08`)* · **Loại B** *(quy tắc v0 có hai cách hiểu thực tế)* |
| **Bằng chứng** | Clip `c02` (*Chùa Láng*, `f00–f19`, `drivable` — `F1=0.000`, `IoU TB=0.372`) và `c01` (*Hoàng Diệu*, `f00–f19`, `drivable` / `lane` / `road_curb` — `F1=0.000`). Ảnh đã tự che mờ mặt người/biển số: [form2_b_c02_f00_blur.jpg](../../reports/evidence/form2_b_c02_f00_blur.jpg) và [form2_b_c01_f00_blur.jpg](../../reports/evidence/form2_b_c01_f00_blur.jpg). *(Nhờ D xác nhận `QCD-26` `privacy_checked=yes` trước khi bấm gửi).* |
| **Quy tắc v0 liên quan & Bất đồng** | Mục 1 `guideline_v0.md` ghi: *"Không gán xe máy, ô tô, xe buýt, người đi bộ, xe đạp. Khi các vật này che một phần tử đường, giữ nguyên nhãn phần tử đường đó và bật cờ `occluded`."* Tuy nhiên v0 **chưa quy định rõ** trên đường 2 chiều không dải phân cách cứng (`c02`) thì `drivable` khoanh **toàn bộ mặt đường giữa 2 `road_curb`** (cách của B — trừ hàng xe máy đỗ cố định sát lề phải) hay **chỉ khoanh nửa đường bên phải vạch tim** (cách của C), cũng như ở `c01` B kéo thẳng polygon qua đuôi ô tô (`occluded=1`) còn C khoét lỗ theo viền xe. Ngoài ra trên `c01`, B gán vạch tim là `dut` còn C gán `lien` (`lane.type kappa=0.000`). |
| **Quy tắc đề xuất (kiểm tra được)** | Khi đường không có dải phân cách cứng giữa hai chiều, polygon `drivable` khoanh **toàn bộ mặt đường lưu thông được giữa hai `road_curb`** (loại trừ dải phương tiện đỗ cố định thành hàng sát lề); khi xe đang chạy/đứng chờ ngắn hạn che khuất đường, **không khoét lõm theo viền xe** mà kéo thẳng cạnh polygon qua chỗ bị che và bật `occluded=1`. **Cách kiểm lại:** rà `20` frame trên CVAT không thấy vết khoét chữ V ở `drivable`, chạy `check_tracks.py` đạt `0` lỗi và chạy `iaa_video.py` kiểm `F1(drivable)` tăng lên `>= 0.85`. |
| **Ảnh hưởng** | `2` clip overlap (`c01`, `c02`) + các clip 2 chiều không dải phân cách / có xe đỗ lề ở Round 2 (`c08`, `c10`; tối thiểu `4` track `drivable` nếu coach duyệt). |
| **Sau khi E gửi** | Chờ E trả mã `cr_id` thật (`CR-vtv24-02`); nếu `Approve` thì kiểm tra khớp `guideline_v1.pdf` & `changelog.md` trước khi bàn giao `ann2` cho E sửa sang `cvat_export/v1/`. |

---

## 2. Bộ lệnh chạy trong ~2 phút cho B ở T6 (khi A/C/D/E nộp xong)

> Lưu ý: `iaa_video.py` hiện nằm trên nhánh `origin/feat/role-a-prelabel-and-code`. Nếu nhánh chính chưa gộp nhánh A trước T6, lấy tạm `iaa_video.py` từ `origin/feat/role-a-prelabel-and-code` hoặc chạy trực tiếp sau khi gộp.

```powershell
# 1. Xác nhận lại kiểm tra QCD-25 & QCD-27
python code/check_dataset.py

# 2. Chạy kiểm QC hình học cho toàn bộ Round 2 (cvat_export/v1/*.xml)
python code/check_tracks.py cvat_export/v1/*.xml

# 3. Chạy tổng hợp phiếu QC 2 (bỏ trùng D/E trên clip riêng, tính N, % lỗi chính, ra quyết định bước 1->5)
python code/qc2_summary.py --qc2 qc2_sheet.csv --edge edge_cases.csv

# 4. Đo đồng thuận so với team-gold (sau khi A chốt cvat_export/team-gold/teamA_c01_gold.xml & c02_gold.xml)
python code/iaa_video.py --gold c01 cvat_export/team-gold/teamA_c01_gold.xml cvat_export/v1/teamA_c01_ann1.xml cvat_export/v1/teamA_c01_ann2.xml cvat_export/v1/teamA_c01_ann3.xml --out reports/iaa_gold_c01.md
python code/iaa_video.py --gold c02 cvat_export/team-gold/teamA_c02_gold.xml cvat_export/v1/teamA_c02_ann1.xml cvat_export/v1/teamA_c02_ann2.xml cvat_export/v1/teamA_c02_ann3.xml --out reports/iaa_gold_c02.md
```
