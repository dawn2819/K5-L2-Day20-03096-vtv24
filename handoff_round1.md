# Handoff sau review Round 1 (Reviewer D)

Chi tiết lỗi và căn cứ nằm trong `review_D_round1.md`. Nhóm đã chốt 2 quy tắc mới, áp dụng ngay:

- **R1 · `drivable` không bật `occluded`.** Polygon đã vẽ vòng tránh xe và người, nên không cần cờ này.
- **R2 · Phạm vi `drivable`:** toàn bộ mặt đường xe chạy được giữa hai mép đường (`road_curb`) hoặc dải phân cách cứng, kể cả làn ngược chiều.
  - Vạch sơn (đứt hay liền) **không** làm ranh giới của `drivable`.
  - Luôn vẽ vòng tránh xe và người. Xem mẫu ở `cvat_export/v0/vtv24_c09_annD.xml`.

Sửa xong thì export **CVAT for video 1.1**, đặt tên `vtv24_cNN_annN.xml` và push lên branch của mình. Đề nghị mỗi người chạy `python code/check_tracks.py` trên file của mình trước khi push.

---

## B – Annotator 2 (Round 2 chuyển sang Guideline owner)

| # | Việc | Clip | Xong khi |
|---|---|---|---|
| 1 | Tắt `occluded` ở **mọi** shape `drivable` (theo R1) | c01, c02, c05, c06 | 0% shape `drivable` còn bật `occluded` (hiện là 100%) |
| 2 | Kéo lại điểm polyline `lane` cho trùng vạch sơn | c05, c06 | Lệch ≤ 5 px so với vạch, theo quy ước Day 11 |
| 3 | Thu polygon `crosswalk` về đúng phần vạch, không lấn xuống phần đường dưới ô tô | c05, f08–f17 | Mép polygon trùng hai đầu vạch |
| 4 | Soát `drivable` theo R2 | c01, c02, c05, c06 | Phủ đến mép đường / dải phân cách cứng và vòng tránh xe |
| 5 | Đổi tên file `teamA_*` thành `vtv24_*` | cả 4 file | Tên đúng mẫu (QCD-27) |
| 6 | Đổi `lane` track #2 thành `type=lien` (vạch là nét liền, EC-02) | c01 | Kappa `lane.type` B–C = 1 |
| 7 | Thêm track `lane` trắng `type=lien` cho vạch sơn sát bó vỉa trái, giữ nguyên `road_curb` #1 (EC-08) | c01 | Có cả `road_curb` và `lane` bên trái |

## C – Annotator 3 (bài dùng làm khung cho guideline v1)

| # | Việc | Clip | Xong khi |
|---|---|---|---|
| 1 | Bổ sung `road_curb` cho bó vỉa trái; giữ `lane` #1 (vạch sơn mép, đúng) (EC-08) | c01 | Có cả `road_curb` và `lane` bên trái |
| 2 | Mở rộng `drivable` theo R2: phủ cả các làn bên cạnh, kể cả bên kia vạch liền, tới mép đường / dải phân cách cứng | c01, c07; soát thêm c02, c08 | Polygon phủ hết mặt đường, vẫn tránh xe |
| 3 | Soát các cảnh báo QCV-23 (nhảy > 10 px) mà E đã chạy ra | c07 (16 dòng), c08 (8 dòng), c01 (2 dòng) | Hết cảnh báo, hoặc ghi lý do do xe di chuyển |
| 4 | Đổi tên: `teamA_c01_ann3` → `vtv24_c01_ann3`, `teamA_c07` → `vtv24_c07_ann3`, `teamA_c08` → `vtv24_c08_ann3`; tương tự cho c02 | cả 4 file | Tên đúng mẫu (QCD-27) |

## E – Guideline owner

| # | Việc | Xong khi |
|---|---|---|
| 1 | Cập nhật `guideline_v1`: thêm R1, R2 vào mục lớp `drivable` và mục `occluded`. **R2 đã đổi:** vạch liền không còn là ranh giới `drivable` (sửa lại bản v1 đã publish) | Có `guideline_v1.pdf` |
| 2 | Ghi `changelog.md`: 2 dòng R1, R2. Cột nguồn ghi `review_D_round1.md` (nhóm không gửi form) | Mỗi dòng có lý do và bằng chứng (clip + số liệu) |
| 3 | Lấy `edge_cases.csv` bản của D (nhánh `feat/role-d-annotations-v0`) thay cho bản trên nhánh E | Chỉ còn một bản trên `main` |
| 4 | `iaa_report.md`: ghi rõ A **bỏ qua** (chỉ có pre-label), v0 chỉ có cặp B–C; v1 đo lại B–C sau khi B, C sửa xong; ghi chú group kappa c01 = 0,000 là do ghép nhầm 2 biển khác nhau (EC-04) | Không còn ô "Chờ ann1" |
| 5 | Tắt `occluded` ở 7/20 shape `drivable` trong `teamA_c10_ann5.xml` (theo R1, xem EC-09) | 0% shape `drivable` còn bật `occluded` |

## A

Không cần sửa. Nhóm không dùng bài của A. File pre-label c01–c04 vẫn giữ để tham khảo.
