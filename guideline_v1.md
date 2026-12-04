# Guideline v1 – Road/SVM (nhóm `vtv24` / `teamA`)

- **Phiên bản:** `v1` (Round 2) · **Ngày:** `04/12/2026` · **Phụ trách:** Vai E (Bùi Thảo Linh) soạn, bàn giao B (Vũ Văn Đằng) giữ ở Round 2
- **Kế thừa:** [guideline_v0.md](guideline_v0.md). Chỉ đổi **2 quy tắc `R1`, `R2`** (đánh dấu 🆕). Phần còn lại giữ nguyên v0.
- **Nguồn thay đổi:** [review_D_round1.md](review_D_round1.md) (đề xuất `CR-1`, `CR-2`) và [handoff_round1.md](handoff_round1.md). Chi tiết và bằng chứng số liệu xem [changelog.md](changelog.md).
- **Dữ liệu áp dụng:** `10` clip `c01–c10` (`200` frame, `1280×720`, `sources.csv`).

---

## 1. Năm lớp nhãn chính (Road v2.0 · `cvat_labels.json`)

**Không gán** xe máy, ô tô, xe tải, xe buýt, người đi bộ, người đi xe đạp. Khi các vật này che `lane`, `road_curb`, `crosswalk`, `stop_line`, `road_arrow`, `road_text`, `traffic_light`, `traffic_sign`, giữ nguyên nhãn đó và bật cờ **`occluded`**. 🆕 **Riêng `drivable` không dùng `occluded`** (xem `R1`).

| # | Lớp | Cách vẽ | Thuộc tính bắt buộc | Lý do chọn (số liệu từ `contact_sheet.jpg`, `10` clip) |
| --- | --- | --- | --- | --- |
| 1 | `drivable` | `polygon` | 🆕 **Không bật `occluded`** (`R1`). Phạm vi theo `R2` | Có mặt ở **10/10 clip**, gồm `2` clip hẻm/vạch mờ (`c02, c08`) |
| 2 | `lane` | `polyline` | `type`: `lien` / `dut` · `color`: `trang` / `vang` | Rõ ở **8/10 clip** (`c01, c03–c06, c09, c10`); mờ/che ở `c02, c08` |
| 3 | `road_curb` | `polyline` | cờ `occluded` khi bị che | Có mặt ở **10/10 clip** |
| 4 | `traffic_light` | `rectangle` | `color*`: `do` / `vang` / `xanh` / `tat` / `khong_ro` | Có mặt ở **3/10 clip** giao lộ (`c01, c03, c05`) |
| 5 | `traffic_sign` | `rectangle` | `group`: `cam` / `nguy_hiem` / `hieu_lenh` / `chi_dan` / `phu` | Có mặt ở **7/10 clip** |

*(`crosswalk`, `stop_line`, `road_arrow`, `road_text` gán bổ sung khi thấy rõ.)*

### 🆕 1.1. Quy tắc riêng cho `drivable` (thay đổi so với v0)

- **R1 · `drivable` không bật `occluded`.** Polygon `drivable` luôn vẽ **vòng tránh** xe và người, nên phần bị che đã nằm ngoài polygon. Mọi shape `drivable` phải có `occluded=0`.
  - *Kiểm được:* `0%` shape `drivable` có `occluded=1` trong XML.
- **R2 · Phạm vi `drivable`.** Gồm làn đang chạy **cộng** mọi làn liền kề ngăn cách bằng **vạch đứt** (`lane.type=dut`), **kể cả làn ngược chiều**.
  - **Dừng** ở mép đường / `road_curb`, dải phân cách cứng, hoặc vạch **liền / đôi liền** (`lane.type=lien`).
  - **Luôn khoét vòng tránh** xe đang chạy, xe dừng chờ, xe đỗ và người.
  - *Kiểm được:* polygon không vượt qua vạch liền hay dải phân cách; không phủ lên thân xe/người; ở đường 2 chiều chỉ có vạch tim đứt thì phủ cả 2 chiều.
  - *Mẫu tham chiếu:* `cvat_export/v0/vtv24_c09_annD.xml` (D, `c09`).

---

## 2. Năm quy tắc bắt buộc cho video (giữ nguyên v0)

1. **Giữ ID xuyên suốt clip (`QCV-21`):** Mỗi phần tử đường giữ **duy nhất 1 track ID** từ lúc xuất hiện đến khi rời khung hình.
2. **Bị che (`occluded`, `QCV-24`):** Bị che **≤ 5 frame liên tiếp** và chắc là cùng vật → giữ ID cũ, nối hình qua chỗ che, bật `occluded=1`. Che **> 5 frame** hoặc không chắc → `outside=1`, mở track mới, ghi `edge_cases.csv`. 🆕 *Không áp dụng cho `drivable` (`R1`).*
3. **Mở / đóng track (`QCV-24`):** Mở khi biển/đèn cao **≥ 8 px** hoặc phần tử đường nhìn rõ; đóng bằng `outside=1` đúng frame đầu tiên vật rời khung.
4. **Đổi thuộc tính theo thời gian (`QCV-22`):** Chỉ đổi thuộc tính tại đúng frame trạng thái thật thay đổi; cấm flicker.
5. **Hình học ổn định (`QCV-23`):** Vẽ `lane`, `road_curb` từ gần ra xa, bám tâm vệt (≤ 5 px). Chỉnh ở keyframe, để CVAT nội suy và kiểm đủ 20 frame tránh giật > 10 px.

---

## 3. Vùng không gán & Quyền riêng tư (`QCD-26`) – giữ nguyên v0

- **Không gán:** chữ ngày/giờ, tốc độ, GPS in trên hình · nắp capo, tay lái/gương · vết bẩn/phản chiếu kính · biển in trên thân xe buýt/tải · phương tiện và người.
- **Riêng tư:** ảnh đưa ra Form, Sheet, Slide phải làm mờ biển số, mặt người, che GPS (D kiểm).

## 4. Đặt tên file (`QCD-27`)

- Export **CVAT for video 1.1**, tên `vtv24_cNN_annN.xml` (`ann1`=A, `ann2`=B, `ann3`=C, `ann4`=D, `ann5`=E). Round 2 lưu trong `cvat_export/v1/`.

---

## 5. Ca còn mở (chưa đổi quy tắc ở v1, xử lý tiếp qua Form)

- Ngưỡng biển/đèn nhỏ ở xa (`EC-01`, `c10` đèn `~3–5 px`).
- Vạch đứt bị bóng cây ngắt quãng: gộp 1 track hay tách (`EC-02`).
- Đồng hồ đếm ngược và biển tên ngõ không thuộc QCVN 41 (`EC-04`, `EC-07`).
- ~~Xe đỗ sát lề trong `drivable`~~ → **đã chốt bằng `R2`**: luôn khoét vòng tránh xe đỗ (`EC-03`, `EC-10`).
