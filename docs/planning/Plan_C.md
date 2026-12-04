# Kế hoạch của C sau khi có video

C phụ trách tạo task CVAT cho cả nhóm. Khi gán nhãn vòng 1, C làm bản `ann3` của hai clip dùng để so sánh (`c01`, `c02`), sau đó làm hai clip riêng (`c07`, `c08`). Ở vòng 2, C sửa bản `ann3` và gom phiếu kiểm chất lượng cho B. Thay `teamX` trong các tên mẫu bằng mã nhóm thực tế.

## 09:30–10:05 · Nhận video và tạo task CVAT

1. **09:30–09:40 · Bàn giao video.** Đưa video hoặc link của mình cho A và coach xem. Gửi E thông tin người quay/chủ xe, ngày và nơi quay, sự đồng ý dùng trong lớp hoặc URL và giấy phép. Lấy mã nhóm, link Drive và project CVAT từ nhóm. Kiểm tra mình có quyền tạo task.
2. **09:40–10:00 · Chuẩn bị trong lúc A cắt ảnh.** B chọn đoạn 4 giây của từng video và đánh dấu hai clip khó nhất. Theo phân công, `c01` là giao lộ có đèn, `c02` là đoạn vạch mờ hoặc bị xe máy che nhiều. C lập danh sách task theo các mã B chốt. Khi A có ảnh, hỗ trợ xem `contact_sheet.jpg` để phát hiện clip mờ, chói hoặc thiếu phần tử đường.
3. **Khi từng clip sẵn sàng · Kiểm hai đầu vào.** Lấy thư mục `frames/cNN/` từ A và đối chiếu dòng `cNN` do E điền trong `sources.csv`. Kiểm đủ 20 JPG của cùng một đoạn liên tục, lấy 5 ảnh/giây, rộng 1280 px, tên có số thứ tự `001` đến `020`. Thiếu hoặc sai ảnh thì báo A cắt lại. Thiếu nguồn hoặc giấy phép thì báo E, chuyển sang clip đã đủ điều kiện.
4. **Trước 10:05 · Tạo task và giao đúng người.** Trong project CVAT của lớp, tạo task, nhập tên, chọn đúng bộ 20 JPG và mở job để kiểm ảnh đầu/cuối. Với mỗi clip dưới đây, dùng cùng bộ ảnh cho mọi bản của clip đó.

   | Clip | Task cần tạo | Người nhận |
   | --- | --- | --- |
   | `c01`, `c02` | Mỗi clip có ba task riêng, ví dụ `teamX_c01_ann1`, `teamX_c01_ann2`, `teamX_c01_ann3` | `ann1` cho A, `ann2` cho B, `ann3` cho C |
   | `c03`–`c10` | Mỗi clip riêng có một task | A nhận `c03/c04`, B nhận `c05/c06`, C nhận `c07/c08`, D nhận `c09`, E nhận `c10` |

   Gửi từng người link task của họ. Đủ 10 clip tương ứng **14 task**. Lúc 10:05, báo A số clip và task thực tế để coach kiểm. Có 8–9 clip hợp lệ thì nhóm tiếp tục với số đó, giữ đủ hai clip chung và ghi số thực vào memo. Dưới 8 clip thì nhận gói dự phòng từ coach. Dừng thu thập ở mốc này.

## 10:05–10:35 · Thử quy tắc và kiểm nhãn máy

5. **10:05–10:20 · Thử một frame theo guideline v0.** Nhận danh sách 4–5 lớp và bản quy tắc đang soạn từ D/E. Mở frame khó nhất của một clip chung trên task của C. A, B và C thử ba frame khác nhau. Gán theo v0, ghi mã clip, số frame, phần tử đang xét, câu quy tắc còn mơ hồ và hai cách có thể hiểu. Gửi E để hoàn thiện guideline một trang và nhật ký ca khó đầu buổi.
6. **10:20–10:35 · Kiểm bản pre-label gốc của `c03`.** Chờ A chạy model và B đưa kết quả vào CVAT. Phối hợp để xem bản gốc trước khi B/D sửa, hoặc dùng bản xuất gốc đã lưu. Theo từng vật qua 20 frame, đếm số lần cùng một vật bị đổi ID. Tìm ba vị trí model bỏ sót, ghi clip, frame, lớp và vật bị thiếu vào nhật ký. Gửi E số ID switch và ba dẫn chứng cho `prelabel_report.md`. B đếm track 1–5, D đếm track 6–10. Nếu chỉ có bản gán tay, báo E phần nào không đo được. Lấy quyết định dùng pre-label nào ở vòng 1 từ E.

## 10:35–11:20 · Gán độc lập và chọn ca cần đối chiếu

7. **10:35–11:05 · Làm `c01_ann3` rồi `c02_ann3`.** Dùng `guideline_v0.pdf` và pre-label đã chốt nếu có. Tự làm trên hai task của C. Giữ kín cách gán với A/B đến Task 5. Với mỗi clip, thực hiện lần lượt như sau.

   - Mở clip từ frame đầu, rà các phần tử thuộc lớp đã chọn. Vẽ hoặc sửa theo track ở các keyframe, cho CVAT nội suy, rồi chạy lại đủ 20 frame để chỉnh chỗ lệch.
   - Giữ một ID khi vật còn trong cảnh. Khi xe máy che vạch, đánh dấu `occluded`. Nếu vạch hiện lại và xác định được là cùng vạch, tiếp tục ID cũ. Nếu không chắc, mở track mới và ghi clip/frame vào nhật ký.
   - Đổi thuộc tính màu đúng frame đèn thực sự chuyển màu. Bỏ qua người, xe và vùng loại trừ trong v0. Ghi danh sách track đã sửa, kèm ít nhất hai chỗ C thực sự sửa pre-label nếu đã dùng nhãn máy.
8. **Sau hai clip chung · Xuất bản vòng 1 và làm clip riêng.** Xuất từng bản bằng **CVAT for video 1.1**. Đưa `teamX_c01_ann3.xml` và `teamX_c02_ann3.xml` cho D đo đồng thuận và E lưu. Sau đó làm `c07`, rồi `c08` theo cùng quy trình, xuất XML cho E và báo D có thể kiểm chéo. Mục tiêu đủ bốn clip là 80 frame C đã xem. Nếu vòng 1 trễ quá 5 phút, báo nhóm giảm `c08` trước và ghi rõ phần đã làm. Giữ đủ hai clip chung và thời gian Task 4–5.
9. **11:05–11:20 · Chọn ba chỗ đồng thuận thấp nhất.** Chờ D đo trên các bản v0 của A, B, C cho hai clip chung, theo ba cặp A–B, A–C, B–C. Cùng A/B đọc bảng F1 theo lớp, độ lệch vạch (px), kappa thuộc tính, số ID switch và flicker. Đánh dấu ba chỗ thấp nhất kèm số đo, clip/frame và lớp. Gửi danh sách cho E ghi báo cáo. Để phần giải thích cách mỗi người gán đến Task 5. **11:20–11:30 nghỉ.**

## 11:30–12:10 · Đề xuất sửa, sửa nhãn và gom phiếu QC

10. **11:30–11:50 · Viết đề xuất số 3.** Mở lại frame đã đánh dấu và giải thích cách C gán để D ghi vào `edge_cases.csv`. Cùng nhóm phân biệt lỗi cá nhân (loại A), quy tắc có hai cách hiểu (B), ảnh quá khó (C), hoặc lỗi dữ liệu (D). Chọn ca B/C thực tế cần đổi quy tắc. Điền tên nhóm/người đề xuất, clip + frame, quy tắc cũ, hai cách hiểu, câu thay thế kiểm tra được, lớp và số track ước tính bị ảnh hưởng. Chuyển cho D kiểm ảnh đã làm mờ biển số, mặt người và che GPS, rồi giao E gửi Google Form. Nếu coach trả `Need info`, bổ sung đúng chứng cứ còn thiếu cho E.
11. **11:50–11:58 · Sửa `ann3` theo v1.** Lấy `guideline_v1.pdf` và `changelog.md` từ E/B, đối chiếu mã form đã được coach duyệt. Giữ riêng XML vòng 1 để D/A còn đối chiếu. Mở lại `c01_ann3`, `c02_ann3`, tìm track thuộc phạm vi thay đổi, sửa đúng các frame chịu ảnh hưởng và xem lại đoạn trước/sau. Xuất riêng XML vòng 2, ghi rõ phiên bản khi giao A đo lại và chốt `team-gold`, đồng thời gửi E lưu. Với ca còn chờ duyệt, giữ quy tắc đang có hiệu lực và báo B.
12. **11:58–12:10 · Gom `qc2_sheet.csv` cho B.** Trong lúc D và E kiểm clip riêng, chuẩn bị phiếu có chỗ ghi clip, frame/track, nhãn được kiểm, mã lỗi, mức lỗi và kết quả. Nhận ít nhất 30 nhãn đã kiểm từ D và 30 từ E. So khóa clip/frame/nhãn để tránh đếm một nhãn hai lần. Nếu tổng mẫu khác nhau dưới 60, báo D/E kiểm thêm. Tổng hợp số nhãn thực kiểm, số lỗi theo mức và tỉ lệ lỗi chính trên số nhãn đã kiểm. Giao phiếu cho B ghép kết quả kiểm dữ liệu QCD-25…27, so với `team-gold` và chốt `decision.md`.

## 12:10–13:00 · Slide 4, trình bày và nộp

13. **12:10–12:20 · Làm slide 4.** Lấy hai ca tiêu biểu từ D và mã form, kết quả duyệt thực tế từ E. Với mỗi ca, ghi clip/frame, chỗ hai người gán khác nhau, quy tắc đề xuất và coach đã xử lý ra sao. Chỉ dùng ảnh D đã kiểm quyền riêng tư. Giao slide cho E ghép `present.pdf`.
14. **12:20–12:50 · Trình bày nếu nhóm có suất.** C nói slide 4 khoảng 45 giây trong 4 phút của nhóm. Giữ sẵn mã form và frame tương ứng để trả lời trong 1 phút hỏi đáp.
15. **12:50–13:00 · Hoàn tất cá nhân.** Xác nhận E đã nhận XML và slide, B đã nhận phiếu QC. Làm exit ticket ba câu (F1, flicker, nguồn hợp lệ) và retro ba ý (chỉ số bất ngờ và lý do, quy tắc đổi nhiều nhất, điều sẽ đổi nếu chọn lại dữ liệu).

Đối chiếu với [hướng dẫn lab](../../../Lab_Day_20.html#nhiem-vu), [lịch phân công](phan_cong.md) và [bảng vai của nhóm](group.md).
