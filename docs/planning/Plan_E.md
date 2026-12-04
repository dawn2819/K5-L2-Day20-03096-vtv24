# Kế hoạch của E sau khi có video

- **Người thực hiện (vai E):** Bùi Thảo Linh — MSSV `2A202603093`

Ở vòng 1, E giữ hồ sơ nguồn, viết guideline, gom file và tự gán clip riêng `c10`. Đến 11:50, E bàn giao guideline cho B, nhận sửa bản `ann2` của hai clip chung và kiểm ít nhất 30 nhãn từ clip riêng. Cuối buổi, E xuất bộ slide và rà gói nộp.

## 09:30–10:05 · Ghi nguồn và báo C khi clip đủ điều kiện

1. **09:30–09:40 · Mở nơi làm việc của nhóm.** Lấy mã nhóm và link Drive, CVAT, Sheet/Form lớp. Kiểm tra trên Drive đã có `raw/`, `frames/`, `cvat_export/`, bảng nguồn, nhật ký ca khó, khung guideline và khuôn 5 slide. Tạo phần còn thiếu. Đưa video của mình cho A và coach xem. Nhận ghi chú nguồn của từng người ngay khi họ giao video.
2. **09:40–09:47 · Ghi nguồn song song với A lọc video.** Đối chiếu từng tên `raw/vNN.mp4` với người giao. Video tự quay cần người quay, ngày, nơi, thiết bị và xác nhận người quay không lái. Dashcam của người quen cần tên viết tắt chủ xe và sự đồng ý dùng trong lớp. Với video Creative Commons, ghi URL, tên kênh và giấy phép cụ thể **trước khi tải**. Nhờ D kiểm trường hợp chưa rõ quyền sử dụng. Nếu nguồn không hợp lệ, báo A loại hoặc thay trước 10:05.
3. **Khi B chốt đoạn 4 giây · Hoàn thiện một dòng trong `sources.csv` cho mỗi clip.** Dùng bảng sau để biết phải lấy thông tin ở đâu.

   | Cột | E lấy và ghi gì |
   | --- | --- |
   | `clip_id`, `video_file` | Mã `c01`…`c10` và tên video gốc tương ứng do A/B chốt |
   | `source_type`, `url_or_owner`, `licence_or_consent` | Chọn `tu_quay`, `dashcam_nguoi_than` hoặc `creative_commons`. Ghi URL hoặc người quay/chủ xe, cùng giấy phép hoặc sự đồng ý tương ứng |
   | `recorded_date`, `location` | Ngày quay nếu biết và quận/huyện, tỉnh/thành từ người cung cấp |
   | `start_time`, `scene`, `conditions` | Mốc đầu đoạn cắt dạng `hh:mm:ss`, loại cảnh B chọn, điều kiện ngày/đêm/mưa |
   | `overlap`, `note` | Ghi `yes` cho `c01` và `c02`. Ghi chữ in trên hình, chói, kính bẩn hoặc vùng phải bỏ qua. Có thể ghi thiết bị hoặc tên kênh ở đây nếu chưa có chỗ khác |

4. **Trước 10:05 · Báo C theo từng clip.** Khi dòng nguồn đã hợp lệ, báo C mã clip và tên video để C đối chiếu 20 ảnh A vừa cắt rồi tạo task CVAT. Nếu còn thiếu giấy phép hoặc sự đồng ý, chỉ rõ dòng còn thiếu để C chuyển sang clip khác. Cần đủ bốn loại cảnh, mỗi loại ít nhất hai clip (giao lộ có đèn, đường có vạch rõ, hẻm/vạch mờ hoặc không vạch, đoạn nhiều biển). Hai clip chung phải còn đủ.
5. **10:05 · Đối chiếu với A trước mặt coach.** Mở `sources.csv` cạnh `frames/` và ảnh ghép `contact_sheet.jpg`. Mục tiêu là 10 video khác nhau, mỗi video một đoạn, mỗi đoạn 20 JPG rộng 1280 px, tổng 200 frame. Lấy từ A/D danh sách clip bị loại và lý do. Có 8–9 clip hợp lệ thì dùng số thực, báo B ghi vào memo. Dưới 8 clip thì nhận gói dự phòng từ coach và ghi rõ nguồn dữ liệu đã dùng. Dừng thu thập sau 10:05.

## 10:05–10:35 · Viết guideline v0 và báo cáo pre-label

6. **10:05–10:20 · Soạn `guideline_v0.pdf` một trang.** Dựa vào contact sheet, lấy từ D danh sách 4–5 lớp Road v2.0 đã chọn và lý do có số liệu. Ghi thuộc tính bắt buộc của mỗi lớp. Nhận từ A năm quy tắc về giữ ID, xử lý bị che, kết thúc track, mở track mới và đổi thuộc tính theo thời gian. Nhận từ B danh sách vùng bỏ qua (chữ giờ/tốc độ/GPS, nắp capo, vết bẩn trên kính). Đưa bản nháp cho A/B/C thử mỗi người một frame khác nhau.
7. **Sau khi A/B/C thử ba frame · Phát v0 cho cả nhóm.** Ghi clip/frame, chỗ còn phân vân và cách hiểu vào nhật ký ca khó, đủ ít nhất ba dòng. Đưa các câu hỏi chưa giải quyết vào guideline. Xuất PDF, gửi link bản v0 cho người gán. Giữ bản này để sau buổi có thể đối chiếu với v1.
8. **10:20–10:35 · Lập `prelabel_report.md` từ clip thử `c03`.** Lấy từ A tên model thực chạy và lớp tương ứng. Chờ B nhập kết quả vào CVAT. Lấy bảng đếm track 1–5 của B và 6–10 của D, cùng số lần đổi ID trước sửa và ba vị trí model bỏ sót do C ghi. Ghi số giữ nguyên, phải sửa, phải xoá và số track người gán phải thêm. Tính tỉ lệ giữ/sửa/xoá trên số track máy đã kiểm, ghi rõ mẫu số. Đưa ba dẫn chứng clip/frame vào báo cáo và nhật ký. Nếu phải dùng model nhẹ hoặc gán tay, ghi đúng cách nhóm đã làm và phần số liệu đo được.
9. **Trước vòng 1 · Thông báo quyết định pre-label.** Cùng nhóm chốt dùng kết quả nào cho lớp nào. Viết hai dòng lý do dựa trên bảng đếm và ca bị bỏ sót, rồi báo A/B/C/D để mọi người vào đúng task.

## 10:35–11:20 · Gán clip riêng, thu XML và ghi đồng thuận

10. **10:35–11:05 · Gán `c10`.** Mở task riêng C giao, dùng v0 và pre-label đã chốt nếu có. Rà các lớp đã chọn trên đủ 20 frame. Sửa hình ở keyframe, xem lại phần CVAT nội suy. Giữ ID nếu còn nhận ra cùng vật, đánh dấu `occluded` khi vật bị che và đổi màu đèn đúng frame chuyển màu thực. Ghi các ca khó vào nhật ký. Xuất **CVAT for video 1.1**, dùng mẫu `teamX_cNN_annN.xml` với mã nhóm và mã người gán thực tế. Nếu bộ dữ liệu đã rút gọn ở 10:05, dùng clip riêng còn lại được nhóm giao cho E.
11. **Khi từng người gán xong · Gom bản vòng 1 vào `cvat_export/`.** Đối chiếu clip và người gán với bảng phân công. Ưu tiên đủ sáu XML của `c01/c02` (mỗi clip có `ann1`, `ann2`, `ann3`) để D tính đồng thuận. Kiểm các XML clip riêng còn trong kế hoạch. Đánh dấu những clip thực sự đã giảm nếu vòng 1 trễ quá 5 phút. Giữ riêng bản v0 và v1, chẳng hạn bằng hai thư mục con, để XML xuất lần sau không ghi đè bản D đã dùng.
12. **11:05–11:20 · Điền kết quả v0.** Chờ D đo hai clip chung theo ba cặp A–B, A–C, B–C. Nhận từ D bảng F1 theo lớp, độ lệch vạch (px), kappa thuộc tính, số ID switch và flicker. Nếu nhóm phải tính tay, ghi cách lấy 5 frame cách đều mỗi clip. Điền một dòng của nhóm vào tab **Bảng đồng thuận**, kèm loại cảnh của cả hai clip. Giúp D lập phần v0 trong `iaa_report.md` với ba chỗ đồng thuận thấp nhất A/B/C đã chọn. **11:20–11:30 nghỉ.**

## 11:30–11:50 · Gửi form, theo dõi duyệt và phát guideline v1

13. **Đầu Task 5 · Nhận ba đề xuất.** A, B, C mỗi người viết một form. Đối chiếu với `edge_cases.csv` của D (ít nhất năm ca, có clip/frame, mô tả, cách từng người gán và loại A–D). Ca loại A là lỗi cá nhân. Ca B/C có thể dẫn tới đổi quy tắc. Với ca D, bổ sung lỗi dữ liệu vào cột `note` của `sources.csv` và ghi vùng cần loại trừ theo quy trình sửa guideline. Sau 10:05 giữ nguyên danh sách clip.
14. **Khi từng đề xuất đủ bằng chứng · Gửi Google Form của lớp.** Kiểm tên nhóm/người đề xuất, clip/frame, quy tắc cũ, hai cách hiểu, câu quy tắc mới có thể kiểm tra, lớp và số track ước tính bị ảnh hưởng. Chờ D xác nhận ảnh đã làm mờ biển số, mặt người và che GPS. Gửi form, lưu mã `cr_id` tự sinh cạnh ca tương ứng. Mục tiêu ít nhất ba form đã gửi và ít nhất một form được duyệt.
15. **Khi coach phản hồi · Xử lý theo từng mã form.**

   | Phản hồi | Việc E làm |
   | --- | --- |
   | `Approve` | Đưa quy tắc đã duyệt vào v1. Ghi một dòng trong `changelog.md` gồm mã form, thay đổi và track/lớp chịu ảnh hưởng. Coach phụ trách thêm ca vào Edge Case Registry chung |
   | `Need info` | Gửi nhận xét cho người đề xuất, bổ sung clip/frame, quy tắc hoặc phạm vi ảnh hưởng rồi gửi lại. Giữ trạng thái chờ và báo B nếu đến lúc chốt quyết định vẫn chưa được duyệt |
   | `Reject` | Ghi lý do coach trả về. Tiếp tục dùng quy tắc đang có hiệu lực cho ca đó |

16. **Bàn giao sang vòng 2.** Xuất `guideline_v1.pdf` theo những thay đổi đã duyệt, gửi kèm changelog cho A/B/C/D. Giao B quyền phụ trách guideline cùng danh sách form còn mở. Bàn giao mã form và trạng thái thật cho C làm slide 4.

## 11:50–12:10 · Đổi vai, sửa `ann2` và kiểm mẫu

17. **11:50–11:58 · Sửa bản `ann2` của B trên cả `c01` và `c02`.** Lấy đúng hai task vòng 1 từ B và kiểm XML v0 đã lưu. Đọc mục thay đổi trong v1, tìm track bị tác động, sửa và xem lại các frame liền kề. Xuất hai bản `ann2` vòng 2, lưu tách phiên bản. Giao ngay cho A để A chốt `team-gold` và đo lại đồng thuận với cùng chỉ số, cùng hai clip. Ca đang chờ dùng quy tắc hiện hành.
18. **11:58–12:06 · Kiểm ít nhất 30 nhãn từ clip riêng.** Thống nhất với D phần mẫu của E để hai người kiểm đủ ít nhất 60 nhãn khác nhau. Với từng nhãn, dùng Phiếu QC 2 mở rộng, ghi clip, frame/track, kết quả, mã và mức lỗi. Ngoài các mã QC1/QC2 của lớp, kiểm QCV-21 (ID nhất quán), QCV-22 (thuộc tính nhảy sai), QCV-23 (hình nhảy quá 10 px không do xe di chuyển) và QCV-24 (bắt đầu/kết thúc track, đánh dấu bị che).
19. **Trước 12:10 · Giao kết quả để B chốt.** Gửi C toàn bộ dòng đã kiểm, kể cả dòng đạt, để C gom `qc2_sheet.csv`. Nếu C báo thiếu mẫu, kiểm bổ sung. Cung cấp B bảng nguồn, frame và ảnh minh chứng cho QCD-25 (nguồn), QCD-26 (riêng tư), QCD-27 (quy cách). Báo cụ thể clip thiếu thông tin nguồn hoặc form còn chờ để B áp quy tắc Hold/Rework/Release đúng thứ tự. Nhận XML `team-gold` của từng clip chung từ A để lưu cùng các bản cá nhân.

## 12:10–13:00 · Xuất slide, kiểm gói và hoàn tất cá nhân

20. **12:10–12:20 · Làm slide 2 và xuất `present.pdf`.** Trên slide 2, ghi ai phụ trách việc gì ở vòng 1 và ai nhận việc ở vòng 2. Nhận slide 1 từ A (dữ liệu/pre-label), slide 3 từ D (đồng thuận v0 → v1), slide 4 từ C (hai ca khó và form), slide 5 từ B (quyết định và bài học). Xếp đúng thứ tự, kiểm số liệu và ảnh đã che thông tin cá nhân, rồi xuất PDF. Mở lại để kiểm đủ năm trang, chữ và bảng đọc được.
21. **12:20–12:50 · Trình bày nếu nhóm có suất.** E nói slide 2 khoảng 45 giây trong 4 phút trình bày và cùng nhóm trả lời câu hỏi trong 1 phút. Mọi nhóm đều nộp PDF, kể cả nhóm không lên trình bày.
22. **12:50–13:00 · Rà gói nộp trong Drive nhóm.** Dùng bảng sau để biết cần lấy phần còn thiếu từ ai. Chỉ lưu dữ liệu trong phạm vi lớp, giữ video gốc trong Drive và không gửi qua email.

   | Kiểm đủ | Đối chiếu với |
   | --- | --- |
   | `sources.csv`, `contact_sheet.jpg`, `frames/` đủ 20 ảnh cho mỗi clip thực dùng | E giữ nguồn, A giữ ảnh |
   | `guideline_v0.pdf`, `guideline_v1.pdf`, `changelog.md`, `prelabel_report.md` | Bản E đã phát, mỗi thay đổi có mã form |
   | `cvat_export/` có XML clip riêng, bản từng người cho hai clip chung và một `team-gold` cho mỗi clip chung | Các người gán và A |
   | `iaa_report.md` đủ v0/v1, `edge_cases.csv` có ít nhất năm ca và mã ít nhất ba form đã gửi | D phụ trách v0 và ca khó, A phụ trách v1 |
   | `qc2_sheet.csv`, `decision.md` đủ năm dòng | C gom phiếu, B chốt kết quả |
   | `present.pdf`, thư mục `code/` chứa các đoạn code nhóm tự viết và đã dùng | E giữ PDF, lấy code từ thành viên phụ trách |

23. **Trước 13:00 · Hoàn tất phần cá nhân.** Làm exit ticket ba câu về F1, flicker và nguồn hợp lệ. Trả lời retro về chỉ số gây bất ngờ và lý do, quy tắc thay đổi nhiều nhất giữa v0/v1, điều sẽ đổi nếu nhóm thu thập lại dữ liệu.

Đối chiếu với [hướng dẫn lab và mẫu nộp](../../../Lab_Day_20.html#san-pham), [lịch phân công](phan_cong.md) và [bảng vai của nhóm](group.md).
