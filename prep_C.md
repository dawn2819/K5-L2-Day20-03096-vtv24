# Hồ sơ chuẩn bị & tác nghiệp vai C (`prep_C.md`)

- **Vai trò:** `C` — Phụ trách tạo **14 task CVAT** cho cả nhóm; Round 1: **Annotator 3** (`c01_ann3`, `c02_ann3`, `c07`, `c08`); Round 2 (Task 6): sửa `ann3` theo `guideline_v1.pdf` + gom `qc2_sheet.csv` cho B; Task 7: **Slide 4** (Edge case & form).
- **Đối chiếu:** [Plan_C.md](Plan_C.md) · [Lab_Day_20.html](Lab_Day_20.html) · [phan_cong.md](phan_cong.md) · [group.md](group.md)

---

## 1. Kết quả kiểm tra đầu vào từ `Day20_data_frames.zip` (Bước 2 & 3 của C)

Đã giải nén [sources.csv](sources.csv) và toàn bộ thư mục [frames/](frames), sinh [contact_sheet.jpg](contact_sheet.jpg) bằng [code/make_contact_sheet.py](code/make_contact_sheet.py) và kiểm tra tự động bằng [code/check_dataset.py](code/check_dataset.py):

- **Quy cách ảnh (`QCD-27`):** Đạt `10/10` clip (`c01`–`c10`), mỗi clip đúng `20` ảnh JPG liên tục đánh số `001`–`020` (`teamA_cNN_001.jpg` … `teamA_cNN_020.jpg`), kích thước đồng nhất `1280×720` (quay ngang), `200/200` mã băm SHA-256 duy nhất (0 ảnh trùng lặp).
- **Nguồn & giấy phép (`QCD-25`):** Toàn bộ 10 dòng trong [sources.csv](sources.csv) trỏ tới video `https://www.youtube.com/watch?v=-dmbiBVPVZg` (*Exploring HANOI - Scenic Downtown Driving Tour - Vietnam 4K*, kênh `Vietnam Silent Routes`, ngày đăng `2024-12-05`). Đã kiểm tra trực tiếp trang YouTube xác nhận video gắn giấy phép **`Creative Commons Attribution license (reuse allowed)`**.
- **Phân bổ 4 loại cảnh:** Đủ mỗi loại `≥ 2` clip:
  - Giao lộ có đèn (`2`): `c01` (overlap), `c03` (clip thử pre-label)
  - Vạch rõ (`3`): `c04`, `c05`, `c10`
  - Hẻm / vạch mờ (`2`): `c02` (overlap), `c08`
  - Nhiều biển (`3`): `c06`, `c07`, `c09`

### Cảnh báo & điểm cần báo A, B, D, E, Coach trước 10:05

1. **Cảnh báo `10 video khác nhau` (`Lab_Day_20.html` mục 3):** Cả 10 clip trong gói zip hiện cắt ở 10 mốc thời gian khác nhau từ **cùng 1 video gốc `-dmbiBVPVZg`** (chưa có clip ban đêm/mưa). Báo ngay A/E hỏi coach ở Kickoff xem gói dữ liệu này có được chấp nhận trực tiếp không hay cần thay bớt bằng các video Creative Commons khác.
2. **Tiền tố tên file `teamA`:** Các ảnh đang mang tên `teamA_cNN_001.jpg`. Đối chiếu lại mã nhóm thực tế (`teamX` trong [group.md](group.md)) trước khi tạo task CVAT và khi xuất file XML `teamX_cNN_annN.xml`.
3. **Quan sát thực tế trên `contact_sheet.jpg` & các clip của C / overlap / pre-label:**
   - `c01` (*Hoàng Diệu* — overlap): Giao lộ có đèn xanh + đồng hồ đếm ngược (`21`→`17`), vạch đường mờ bị ô tô/xe máy che, biển chỉ dẫn tròn xanh bị xe máy che ở `f020`, mép phân cách sơn đỏ-trắng ở trái. **Biển số rõ** (`29D-023.95`, `29-B1 355.19`, `30A-503.26`).
   - `c02` (*Chùa Láng* — overlap): Phố hẹp bóng cây, vạch tim đường rất mờ, xe máy đỗ kín lề phải; có **mặt người** bên vỉa hè trái (`f001`).
   - `c03` (*Hùng Vương* — clip thử pre-label Task 2): Ngã tư rộng có đèn đỏ + bộ đếm giây (`44`→`42`), biển cấm rẽ trái (`f001`), vạch đi bộ mờ, vạch vàng kép dưới bóng râm.
   - `c07` (*Bưởi* — riêng của C): [sources.csv](sources.csv) ghi cảnh `nhiều biển`, nhưng ảnh thực tế bị xe buýt `MINH TÂN` (`51B-013.39`) che giữa đường và chủ yếu chỉ thấy 1 cột biển trạm xe buýt + 1 biển tam giác vàng khuất tán cây bên phải → **báo B kiểm lại phân loại cảnh hoặc ghi chú vào `note`**.
   - `c08` (*Thụy Khuê* — riêng của C): Phố nhỏ, vạch vàng tim đường rất mờ dưới bóng cây, có `road_curb`, nhiều xe máy đi ngược chiều (mặt người rõ ở `f020`), biển cấm dừng/đỗ phía xa bên phải.
4. **Quyền riêng tư (`QCD-26` & `Lab_Day_20.html` mục 3):** Không đẩy `Day20_data_frames.zip` / `frames/` / `raw/` lên repo GitHub công khai (dữ liệu chỉ lưu trong Drive nhóm của lớp). Mọi ảnh chụp gửi vào Google Form (Task 5) hoặc Slide 4 (Task 7) đều phải **làm mờ biển số và mặt người** rồi đưa D kiểm trước.

---

## 2. Danh sách 14 Task CVAT cần tạo (Bước 4 của C · trước 10:05)

> Thay `teamX` bằng mã nhóm thực tế trước khi tạo task trên Project CVAT của lớp. Mỗi task upload đủ `20` ảnh JPG trong thư mục nguồn tương ứng và mở job kiểm ảnh `001` & `020`.

| STT | Tên Task CVAT | Nguồn ảnh (`20` JPG) | Loại clip / Cảnh (`sources.csv`) | Người nhận | Trạng thái | Link Job / Task CVAT |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | `teamX_c01_ann1` | `frames/c01/` | Overlap · Giao lộ có đèn (`Hoàng Diệu`) | **A** | `[ ]` Chưa tạo | `[Dán link]` |
| 2 | `teamX_c01_ann2` | `frames/c01/` | Overlap · Giao lộ có đèn (`Hoàng Diệu`) | **B** | `[ ]` Chưa tạo | `[Dán link]` |
| 3 | `teamX_c01_ann3` | `frames/c01/` | Overlap · Giao lộ có đèn (`Hoàng Diệu`) | **C** | `[ ]` Chưa tạo | `[Dán link]` |
| 4 | `teamX_c02_ann1` | `frames/c02/` | Overlap · Hẻm–vạch mờ (`Chùa Láng`) | **A** | `[ ]` Chưa tạo | `[Dán link]` |
| 5 | `teamX_c02_ann2` | `frames/c02/` | Overlap · Hẻm–vạch mờ (`Chùa Láng`) | **B** | `[ ]` Chưa tạo | `[Dán link]` |
| 6 | `teamX_c02_ann3` | `frames/c02/` | Overlap · Hẻm–vạch mờ (`Chùa Láng`) | **C** | `[ ]` Chưa tạo | `[Dán link]` |
| 7 | `teamX_c03` | `frames/c03/` | Riêng (+ thử Pre-label T2) · Giao lộ có đèn (`Hùng Vương`) | **A** | `[ ]` Chưa tạo | `[Dán link]` |
| 8 | `teamX_c04` | `frames/c04/` | Riêng · Vạch rõ (`Văn Cao`) | **A** | `[ ]` Chưa tạo | `[Dán link]` |
| 9 | `teamX_c05` | `frames/c05/` | Riêng · Vạch rõ (`Huỳnh Thúc Kháng`) | **B** | `[ ]` Chưa tạo | `[Dán link]` |
| 10 | `teamX_c06` | `frames/c06/` | Riêng · Nhiều biển (`Trần Duy Hưng`) | **B** | `[ ]` Chưa tạo | `[Dán link]` |
| 11 | `teamX_c07` | `frames/c07/` | Riêng · Nhiều biển (`Bưởi`) | **C** | `[ ]` Chưa tạo | `[Dán link]` |
| 12 | `teamX_c08` | `frames/c08/` | Riêng · Hẻm–vạch mờ (`Thụy Khuê`) | **C** | `[ ]` Chưa tạo | `[Dán link]` |
| 13 | `teamX_c09` | `frames/c09/` | Riêng · Nhiều biển (`Cầu Giấy`) | **D** | `[ ]` Chưa tạo | `[Dán link]` |
| 14 | `teamX_c10` | `frames/c10/` | Riêng · Vạch rõ (`Nguyễn Chí Thanh`) | **E** | `[ ]` Chưa tạo | `[Dán link]` |

---

## 3. Checklist cá nhân của C trước và đầu buổi học

### Việc cần người dùng (vai C) tự thao tác trên tài khoản cá nhân
- [ ] Điền tên thật 5 thành viên (`A–E`), mã nhóm (`teamX`), link Drive nhóm và link Project CVAT vào [group.md](group.md).
- [ ] Đăng nhập được vào **Google Drive nhóm** và **Project CVAT của lớp**; xác nhận tài khoản có quyền tạo task.
- [ ] Xem lại **slide Day 11** (hệ nhãn, QCVN 41, Phiếu QC 1) và **bài giảng Day 20**.
- [ ] Lên giao diện web CVAT tạo đủ **14 task** theo bảng mục 2, kiểm ảnh đầu/cuối (`001`, `020`), gửi link cho từng thành viên và báo **A** đủ `10` clip / `14` task lúc `10:05`.

### Nhật ký ghi chú sẵn sàng cho T1–T3 của C
- **T1 (10:05–10:20):** Mở frame khó nhất trên `teamX_c01_ann3` hoặc `teamX_c02_ann3` theo `guideline_v0.pdf` để tìm câu quy tắc có thể hiểu theo 2 cách (ví dụ: có gán `traffic_light` phụ ở phía xa hay không; tách/nối track vạch tim đường mờ dưới bóng cây khi bị xe che ở `c02`; đồng hồ đếm ngược gắn kèm hay tách khỏi `traffic_light` ở `c01`).
- **T2 (10:20–10:35):** Trên bản pre-label gốc của `c03`, đếm đủ số **ID switch** qua 20 frame trước khi sửa và ghi **3 vị trí model bỏ sót** (gửi E viết [prelabel_report.md](prelabel_report.md)).
- **T3 (10:35–11:05):** Gán `c01_ann3` → `c02_ann3` (ngồi tách A, B; không trao đổi đến T5; sửa ở keyframe + nội suy, ghi ≥ 2 chỗ đã sửa pre-label) → xuất `CVAT for video 1.1` (`cvat_export/v0/teamX_c01_ann3.xml`, `teamX_c02_ann3.xml`) → gán `c07`, `c08` (nếu trễ > 5′ thì bớt `c08` trước).
