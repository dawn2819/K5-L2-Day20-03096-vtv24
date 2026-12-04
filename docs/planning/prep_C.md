# Hồ sơ chuẩn bị & tác nghiệp vai C (`prep_C.md`)

- **Vai trò:** `C` — Làm trên **CVAT local (`http://localhost:8080`)** theo nguyên tắc **ai làm phần nấy**:
  - Round 1: **Annotator 3** — tự tạo và gán `c01_ann3`, `c02_ann3` (overlap), sau đó `c07`, `c08` (riêng của C) — tổng `80` frame. *(Tuỳ chọn mở thêm `c03` để kiểm bản pre-label ở Task 2).*
  - Round 2 (Task 6): sửa `ann3` theo `guideline_v1.pdf` + gom `qc2_sheet.csv` cho B.
  - Task 7: **Slide 4** (Edge case & form).
- **Đối chiếu:** [Plan_C.md](Plan_C.md) · [Lab_Day_20.html](../../../Lab_Day_20.html) · [phan_cong.md](phan_cong.md) · [group.md](group.md)

---

## 1. Kết quả kiểm tra hạ tầng CVAT local & dữ liệu đầu vào

- **CVAT local:** Docker đang chạy `cvat/server:v2.83.0` + `cvat/ui:v2.83.0-vf3d` tại `http://localhost:8080`, `manage.py health_check` toàn bộ backend báo `working`, `cvat_sdk 2.83.0` đã cài sẵn.
- **Dữ liệu (`Day20_data_frames.zip` → `frames/` & `sources.csv`):**
  - Đã giải nén [sources.csv](../../sources.csv) và `frames/c01`–`frames/c10`, tạo [contact_sheet.jpg](../../contact_sheet.jpg) bằng [code/make_contact_sheet.py](../../code/make_contact_sheet.py) và chạy [code/check_dataset.py](../../code/check_dataset.py).
  - **Quy cách ảnh (`QCD-27`):** `10/10` clip đủ `20` JPG `001`–`020`, `1280×720` quay ngang, `200/200` mã băm SHA-256 duy nhất, không dính chữ giờ/tốc độ/GPS hay nắp capo.
  - **Nguồn Creative Commons (`QCD-25`):** Cả 10 dòng trỏ tới https://www.youtube.com/watch?v=-dmbiBVPVZg (*Vietnam Silent Routes*, đăng `2024-12-05`, xác nhận trực tiếp có `Creative Commons Attribution license (reuse allowed)`).
  - **4 loại cảnh & overlap:** Đủ `giao lộ có đèn` (`c01`, `c03`), `vạch rõ` (`c04`, `c05`, `c10`), `hẻm/vạch mờ` (`c02`, `c08`), `nhiều biển` (`c06`, `c07`, `c09`); overlap là `c01`, `c02`.

### Cảnh báo & điểm cần báo A, B, D, E, Coach

1. **Cả `10` clip cắt từ `1` video gốc (`-dmbiBVPVZg`):** `Lab_Day_20.html` mục 3 ghi *"10 video khác nhau. Mỗi video chỉ lấy 1 đoạn"*. Cần báo A/E hỏi coach xem gói zip này có được dùng thẳng không; nếu coach yêu cầu thêm nguồn khác nhau, có sẵn 2 link CC `1080p` từ Wikimedia Commons đã kiểm: `Saigon_traffic-oVbn3HeLDA0.webm` (Gò Vấp, TP.HCM, `CC BY-SA 4.0`) và `Veturado_sur_motorciklo_apud_Hue.webm` (Huế, `CC BY-SA 4.0`).
2. **Tiền tố tên file `teamA`:** Các JPG trong `frames/` đang đặt `teamA_cNN_001.jpg`. Xác nhận mã nhóm thật (`teamX` trong [group.md](group.md)) để đặt tên task và file export `teamX_cNN_annN.xml` đồng bộ.
3. **Quan sát thực tế trên clip của C & overlap / pre-label:**
   - `c01` (*Hoàng Diệu* — `c01_ann3`): Đèn xanh + bộ đếm giây (`21`→`17`), biển chỉ dẫn tròn xanh bị xe máy che ở `f020`, mép phân cách đỏ-trắng bên trái, vạch mờ; biển số rõ (`29D-023.95`, `29-B1 355.19`, `30A-503.26`).
   - `c02` (*Chùa Láng* — `c02_ann3`): Hẻm/phố bóng cây, vạch tim đường rất mờ, xe máy đỗ kín lề phải; mặt người ở vỉa hè trái (`f001`).
   - `c03` (*Hùng Vương* — Task 2 pre-label): Ngã tư đèn đỏ + đếm giây (`44`→`42`), biển cấm rẽ trái (`f001`), vạch đi bộ mờ, vạch vàng kép dưới bóng cây.
   - `c07` (*Bưởi* — riêng C): `sources.csv` ghi `nhiều biển` nhưng thực tế xe buýt `MINH TÂN` (`51B-013.39`) che giữa đường, chỉ thấy 1 biển trạm xe buýt + 1 biển cảnh báo tam giác vàng khuất tán cây → **báo B kiểm lại phân loại cảnh**.
   - `c08` (*Thụy Khuê* — riêng C): Phố nhỏ, vạch vàng tim đường cực mờ dưới bóng cây, nhiều xe máy ngược chiều (mặt người rõ ở `f020`), biển cấm dừng/đỗ phía xa bên phải.
4. **Quyền riêng tư (`QCD-26`):** Không đẩy `Day20_data_frames.zip` / `frames/` / `raw/` lên GitHub công khai; mọi ảnh đưa vào Form (T5) hoặc Slide 4 (T7) phải làm mờ biển số và mặt người rồi đưa D kiểm trước.

---

## 2. Phần việc CVAT local của C (ai làm phần nấy)

- **Script tự động tạo & xuất XML:** [code/cvat_setup/setup_cvat_c.py](../../code/cvat_setup/setup_cvat_c.py)
- **Schema nhãn Road v2.0 (dùng cho Project hoặc dán vào Raw labels trong UI):** [code/cvat_setup/road_v2_labels.json](../../code/cvat_setup/road_v2_labels.json)
  - Gồm 9 lớp Road v2.0 (`lane`, `drivable`, `traffic_light` có thuộc tính `color` bật `mutable=true`, `traffic_sign` có `group`, `road_curb`, `crosswalk`, `stop_line`, `road_arrow`, `road_text`). Nếu nhóm chọn 4–5 lớp chính ở Task 1, chỉ dùng đúng các lớp đã chốt trong `guideline_v0.pdf`.

| STT | Tên Task trên CVAT local | Nguồn ảnh (`20` JPG) | Vai trò trong buổi | Trạng thái |
| --- | --- | --- | --- | --- |
| 1 | `{team}_c01_ann3` | `frames/c01/` | Overlap 1 · Giao lộ có đèn (`Hoàng Diệu`) | `[ ]` Chưa tạo |
| 2 | `{team}_c02_ann3` | `frames/c02/` | Overlap 2 · Hẻm–vạch mờ (`Chùa Láng`) | `[ ]` Chưa tạo |
| 3 | `{team}_c07` | `frames/c07/` | Riêng của C · Nhiều biển (`Bưởi`) | `[ ]` Chưa tạo |
| 4 | `{team}_c08` | `frames/c08/` | Riêng của C · Hẻm–vạch mờ (`Thụy Khuê`) | `[ ]` Chưa tạo |
| *(Tuỳ chọn T2)* | `{team}_c03` | `frames/c03/` | Chỉ tạo nếu cần mở xem pre-label `c03` ở Task 2 | `[ ]` Tuỳ chọn |

### Lệnh chạy nhanh cho C (không cần gửi mật khẩu lên chat)

```powershell
# 1. Kiểm tra thử schema & đủ 80 ảnh (không cần đăng nhập)
python code/cvat_setup/setup_cvat_c.py --dry-run --team teamA

# 2. Tạo Project + 4 task của C trên http://localhost:8080 (hỏi username/password trực tiếp trong terminal)
python code/cvat_setup/setup_cvat_c.py --team teamA --username <cvat_username>

# (Tuỳ chọn: thêm --include-c03 nếu muốn tạo thêm task c03 để soi pre-label Task 2)
# (Sau khi gán xong Round 1 / Round 2, export tự động CVAT for video 1.1 XML:)
python code/cvat_setup/setup_cvat_c.py --team teamA --username <cvat_username> --export v0
python code/cvat_setup/setup_cvat_c.py --team teamA --username <cvat_username> --export v1
```
