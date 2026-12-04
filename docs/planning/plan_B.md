# Kế hoạch người B · Vũ Văn Đằng (2A202603046) · Lab Day 20 · 04/12/2026

B có hai lần bàn giao quan trọng. **Trước 11:05**, giao cho D hai bản nhãn độc lập `c01_ann2` và `c02_ann2` để đo đồng thuận. **Trước 12:10**, nhận kết quả kiểm mẫu từ C và bản chuẩn từ A để chốt `qc2_sheet.csv` cùng memo 5 dòng trong `decision.md`. E sửa lại bản `ann2` ở vòng 2. B phụ trách quy tắc, kết quả QC và slide 5.

## Trước 09:30 · Chuẩn bị từ đầu

- [x] Đã điền Vũ Văn Đằng (2A202603046) ở hàng B trong [bảng thành viên](group.md).
- [ ] Thử đăng nhập CVAT và Drive nhóm, lấy link Sheet và Google Form của lớp từ E. Mở lại slide Day 11 để tra mã lỗi QC và đọc [hướng dẫn lab](../../../Lab_Day_20.html).
- [ ] Chuẩn bị ít nhất 2 video giao thông Việt Nam hoặc 2 link Creative Commons. Chọn video ngang, camera trước cố định, từ 720p, người quay không lái. Gửi E tên người quay/chủ xe, ngày, nơi quay và sự đồng ý dùng trong lớp, hoặc URL, tên kênh và giấy phép cụ thể.
- [ ] **Nếu tiếp tục từ thư mục hiện tại**, mở [bảng nguồn](../../sources.csv), [ảnh tổng hợp](../../contact_sheet.jpg) và [guideline v0](../guideline/guideline_v0.md). Đã có 10 thư mục × 20 JPG. Cả 10 dòng nguồn dùng cùng một video YouTube ở các thời điểm khác nhau. Báo A, D, E và coach ở kickoff để xử lý trước 10:05. Ghi nhận hướng xử lý của coach trước khi tính số clip hợp lệ.
- [ ] **Để biết bắt đầu ở đâu**, kiểm tra task của B với C. Thư mục `cvat_export/v0/` hiện chưa có XML của B, báo cáo pre-label còn chờ bảng đếm của B, còn [phiếu QC2](../../qc2_sheet.csv) mới có hàng tiêu đề. Nếu task CVAT đã có nhãn đang làm, mở đúng job và tiếp tục từ lần lưu gần nhất.

## 09:30–10:05 · Kickoff và T0, chọn đoạn cắt

1. **09:30–09:40** · Đưa nguồn của B cho A và coach xem. Xác nhận mã nhóm `vtv24`, tiền tố ảnh/XML đang dùng `teamA` và hai clip chung A/B/C sẽ gán độc lập. Nếu cần bổ sung nguồn, ưu tiên video đã mang theo để A còn thời gian cắt.
2. **09:40–10:05** · Với từng video hợp lệ, chọn **một đoạn liên tục 4 giây**. Gửi A mã clip, tên video, `start_time` dạng `hh:mm:ss` để cắt 5 frame/giây, rộng 1280 px. Gửi E cùng mốc cắt, loại cảnh, điều kiện và ghi chú vùng bị che để điền bảng nguồn. C nhận 20 ảnh từ A và tạo task sau khi E xác nhận dòng nguồn hợp lệ.
3. Đếm clip theo bốn loại cảnh, mỗi loại cần ít nhất 2. Bảng nguồn hiện ghi 2 giao lộ có đèn, 3 đường vạch rõ, 2 hẻm/vạch mờ và 3 đoạn nhiều biển. Xem lại `c07` theo ghi chú của C vì xe buýt che nhiều biển. Nếu đổi phân loại hoặc thay nguồn trước mốc kiểm, đếm lại cả bốn nhóm.

| Clip B cần nhận diện | Mốc trong bảng nguồn hiện tại | Việc B làm |
| --- | --- | --- |
| `c01` · Hoàng Diệu | `00:35:13` | Giao lộ có đèn, clip chung thứ nhất. Nhận task `ann2` từ C. |
| `c02` · Chùa Láng | `00:13:49` | Hẻm/vạch mờ, clip chung thứ hai. Nhận task `ann2` từ C. |
| `c03` · Hùng Vương | `00:40:09` | Dùng để B kiểm nhãn máy ở T2. A phụ trách bản gán vòng 1 của clip này. |
| `c05` · Huỳnh Thúc Kháng | `00:16:36` | Clip riêng của B, cảnh vạch rõ. |
| `c06` · Trần Duy Hưng | `00:05:13` | Clip riêng của B, cảnh nhiều biển. |

**Mốc coach kiểm lúc 10:05.** Đối chiếu số video gốc khác nhau, số clip hợp lệ, số frame và hai clip chung. Với 8–10 clip hợp lệ và đủ hai clip chung, tiếp tục với số thực và ghi vào memo. Dưới 8 clip, nhóm dùng gói dự phòng của coach và được tối đa 3/10 điểm thu thập. Dừng thu thập ở mốc này. Nếu coach cho phép dùng gói 10 đoạn cùng nguồn, ghi rõ quyết định và số nguồn gốc thực tế.

## 10:05–10:35 · T1 thử guideline, T2 đánh giá pre-label

1. **10:05–10:20 · Thử một frame.** Chọn một frame khác frame A và C thử. Đối chiếu năm lớp chính trong v0 là `drivable`, `lane`, `road_curb`, `traffic_light`, `traffic_sign`. Rà chữ giờ/tốc độ/GPS, nắp capo, gương, vết bẩn/phản chiếu kính và biển in trên thân xe. Gán các phần tử đường thuộc phạm vi v0. Gửi E mã clip/frame, vùng cần bỏ qua và câu quy tắc còn mơ hồ nếu có.
2. **10:20–10:35 · Nhập nhãn máy vào task thử `c03`.** Nhận XML gốc từ A. Báo cáo nhóm dẫn tới `cvat_export/prelabel/vtv24_c03_prelabel.xml` trên nhánh `origin/feat/role-a-prelabel-and-code`. Giữ bản gốc cho C đếm ID switch trước sửa. Đối chiếu thuộc tính với [bộ nhãn CVAT](../../cvat_labels.json), chẳng hạn `red` tương ứng `do`. Giá trị chưa có ánh xạ rõ thì thống nhất với A/E. Nhập bản tương thích theo định dạng **CVAT for video 1.1**, mở lại frame đầu/cuối để kiểm đúng clip.
3. **Kiểm 5 track đầu trong danh sách máy.** Cùng D thống nhất thứ tự và ghi cả ID gốc vì ID XML bắt đầu từ 0 và có khoảng trống. Theo danh sách trong [báo cáo pre-label](../../prelabel_report.md), năm vị trí đầu có ID `0, 1, 2, 3, 4`. D kiểm vị trí 6–10. Với từng track của B, xem suốt đoạn xuất hiện, ghi ID, lớp, frame có vấn đề, chọn *giữ / sửa / xoá* và mô tả thao tác. Ghi riêng vật máy bỏ sót mà người gán phải thêm. Đối chiếu với D để mỗi vật bỏ sót chỉ tính một lần.
4. **Giao E bảng đếm.** Kiểm `giữ + sửa + xoá = số track máy B thực kiểm`. Tỉ lệ giữ là số giữ chia cho số track máy đã kiểm, tương tự cho sửa và xoá. E cộng số đếm của B/D rồi tính tỉ lệ chung. Lấy quyết định theo lớp trước vòng 1. Báo cáo hiện chọn nhãn máy làm điểm bắt đầu cho vùng xe chạy, mép đường và đèn, đồng thời yêu cầu gán tay vạch làn và biển Việt Nam.

## 10:35–11:20 · T3 gán độc lập, T4 đọc đồng thuận

1. **10:35–11:05 · Làm theo thứ tự `c01_ann2 → c02_ann2 → c05 → c06`.** Mỗi clip có 20 frame, đủ bốn clip là 80 frame. Dùng đúng task B nhận từ C và guideline v0. Làm riêng hai clip chung, giữ phần giải thích và đối chiếu cách gán với A/C đến T5.
2. **Trong từng clip**, vẽ hoặc chỉnh ở keyframe, để CVAT nội suy rồi xem lại đủ 20 frame. Vẽ `lane` và `road_curb` từ gần ra xa. Theo v0, vật bị che tối đa 5 frame liên tiếp và còn nhận ra thì giữ ID, bật `occluded`. Che lâu hơn hoặc mất dấu thì đóng track, ghi ca khó và mở ID mới khi vật hiện lại. Đóng bằng `outside` khi vật rời khung. Đổi màu đèn đúng frame chuyển trạng thái. Ghi clip, ID, frame và trước/sau cho ít nhất hai chỗ B thực sự sửa pre-label. Với clip dùng nhãn máy, theo yêu cầu ghi minh chứng từng clip trong báo cáo của nhóm.
3. **Xuất ngay khi xong hai clip chung** bằng **CVAT for video 1.1** vào `cvat_export/v0/`, đặt tên `teamA_c01_ann2.xml`, `teamA_c02_ann2.xml`. Gửi D để đo, E để gom. Làm tiếp và xuất `teamA_c05_ann2.xml`, `teamA_c06_ann2.xml` cho E, báo D kiểm chéo clip riêng. Nếu T3 trễ quá 5 phút, báo nhóm giảm `c06` trước và ghi rõ phần thực làm. Giữ đủ hai clip chung, T4 và T5.
4. **11:05–11:20 · Đọc số v0 của D.** Trên `c01/c02`, đối chiếu ba cặp A–B, A–C, B–C theo F1 từng lớp, độ lệch vạch (px), kappa thuộc tính, ID switch và flicker. Cùng A/C đánh dấu **ba chỗ đồng thuận thấp nhất**, kèm clip/frame, lớp, cặp và số đo để E ghi [báo cáo IAA](../../iaa_report.md). Nếu F1 > 0,95, rà nhật ký sửa và tính độc lập. Nếu công cụ chưa chạy kịp, lab cho phép tính tay trên 5 frame cách đều mỗi clip và ghi cách lấy mẫu. **11:20–11:30 nghỉ.**

## 11:30–11:50 · T5 giải thích bất đồng và viết form số 2

1. Mở frame có bất đồng thật. Giải thích B gán gì và dựa vào câu nào của v0. Gửi D nội dung cho cột `ann2_action` trong [nhật ký ca khó](../../edge_cases.csv). Cùng nhóm xác định loại A (một người gán sai), B (quy tắc có hai cách hiểu), C (hình quá khó) hoặc D (lỗi dữ liệu). Với lỗi dữ liệu, báo E ghi vào `sources.csv`.
2. Chọn ca B/C cần sửa quy tắc cho **form số 2 của B**. Điền người đề xuất, clip/frame, bằng chứng, câu v0, hai cách hiểu thực tế, câu thay thế có thể kiểm tra, lớp và số track chịu ảnh hưởng. Nhờ D kiểm ảnh đã làm mờ mặt, biển số và che GPS. Giao E gửi Google Form và nhận mã `cr_id` thật.
3. Theo dõi phản hồi. `Approve` thì đối chiếu câu mới với [changelog](../../changelog.md) và guideline v1 do E phát. `Need info` thì bổ sung đúng chứng cứ coach yêu cầu. `Reject` thì ghi lý do và tiếp tục theo quy tắc hiện hành. Nhóm cần tối thiểu 5 ca khó và 3 form. Mọi thay đổi quy tắc phải có mã form đã duyệt.

## 11:50–12:10 · T6 đổi vai, kiểm QC và quyết định

| Thời gian | B thực hiện | Dữ liệu cần nhận |
| --- | --- | --- |
| 11:50–11:58 | Nhận quyền phụ trách guideline, rà v1 với changelog và danh sách form còn chờ. Giao E hai task `ann2`, xác nhận XML v0 đã lưu riêng. B bắt đầu rà QCD trên toàn bộ lô. | E sửa `ann2`, D sửa `ann1`, C sửa `ann3` theo các thay đổi đã duyệt. Mỗi người xuất bản sửa vào `cvat_export/v1/`. |
| 11:58–12:06 | So từng bản v1 với bản chuẩn của **cùng clip** trên cả `c01` và `c02`. Ghi F1 từng bản, clip và cách tổng hợp. | A chốt hai XML `team-gold` và đo IAA v1. D và E mỗi người kiểm ít nhất 30 nhãn trên các clip riêng. C gom cả dòng đạt lẫn dòng lỗi vào phiếu. |
| 12:06–12:10 | Rà mẫu, đếm lỗi, áp quy tắc bên dưới, hoàn thành memo và giao E. | Lấy số IAA v0/v1 từ D/A, phiếu từ C, trạng thái form và số nguồn từ E. |

**Ba kiểm tra dữ liệu.** Từ thư mục dự án chạy `python code/check_dataset.py` (cần Pillow) rồi đọc phần cảnh báo trong đầu ra. Script có thể trả mã thoát 0 dù có cảnh báo.

| Mã | B kiểm gì | Ghi bằng chứng |
| --- | --- | --- |
| QCD-25 · nặng | Rà từng dòng nguồn, quyền sử dụng và giấy phép/đồng ý với D/E. Đếm riêng video gốc khác nhau. | Ghi mã clip, trường còn thiếu và người bổ sung. Thiếu thông tin nguồn thì Hold. Nguồn không được phép thì loại clip. Ghi riêng việc nhiều đoạn cùng nguồn và phản hồi của coach. |
| QCD-26 · chính | Cùng D xem **từng ảnh** dùng trong slide, form và Sheet chung. Soi mặt người, biển số và tọa độ GPS. | Ghi vị trí ảnh, lỗi và kết quả sau che. Đây là phần kiểm bằng mắt. |
| QCD-27 · nhẹ | Đọc kết quả kiểm 20 JPG/clip, rộng 1280 px, tên đúng tiền tố và mã clip, thứ tự `001–020`, frame trùng. | Ghi clip/file sai và số lỗi thực tế. |

**Cách chạy so với bản chuẩn.** Công cụ của A trên nhánh `origin/feat/role-a-prelabel-and-code` dùng chế độ `--gold` của `code/iaa_video.py`. Trong bản làm việc có script, dùng cú pháp `python code/iaa_video.py --gold c01 GOLD_XML ANN1_XML ANN2_XML ANN3_XML`, thay bốn đối số XML bằng đường dẫn thực tế theo đúng thứ tự. Lặp cho `c02`. Dùng F1 so với gold cho slide 5, dùng chỉ số đồng thuận giữa ba người ở v0/v1 cho dòng 3 của memo.

**Cách chốt phiếu.** So khóa clip + frame/track + nhãn để bỏ đếm trùng giữa D và E. Gọi số nhãn khác nhau đã kiểm trên clip riêng là N. Ghi riêng kết quả gold trên clip chung và kiểm QCD cấp dữ liệu. Dùng số lỗi chính trong mẫu chia N × 100 để xét ngưỡng. Ví dụ với 60 nhãn, 3 lỗi chính bằng 5%, còn 4 lỗi chính vượt 5%. Đây chỉ là ví dụ tính ngưỡng.

| Xét theo thứ tự | B xử lý |
| --- | --- |
| 1. N < 60 | Giao D/E kiểm bổ sung các nhãn khác, C cập nhật phiếu rồi B tính lại. |
| 2. Có ít nhất 1 lỗi nặng | **Rework**. Riêng QCD-25 do thiếu thông tin nguồn thì **Hold** đến khi bổ sung. |
| 3. Lỗi chính > 5% | **Rework**. |
| 4. Còn ca chưa rõ chờ coach duyệt | **Hold** và ghi mã ca/form. |
| 5. Đã qua các bước trên | **Release**. |

Điền đúng **5 dòng** của [memo quyết định](../../decision.md) bằng số thực. Dòng 1 ghi nhóm, phiên bản, ngày, số clip/frame và phân bố nguồn. Dòng 2 ghi N, lỗi nặng, tỉ lệ lỗi chính/nhẹ và số lỗi QCD. Dòng 3 ghi F1, kappa, ID switch v0 → v1. Dòng 4 ghi quyết định và lý do gắn với số đo hoặc mã lỗi. Dòng 5 ghi rủi ro còn lại. Đối chiếu số liệu với phiếu trước khi giao E.

## 12:10–13:00 · Slide 5, trình bày và nộp bài

- [ ] **12:10–12:20** · Điền slide 5 trong [khuôn trình bày](../../present/present_template.md). Ghi N, số và tỉ lệ lỗi chính, lỗi nặng/nhẹ/QCD, F1 so với gold, quyết định, rủi ro và một bài học từ ca thật. Đối chiếu từng số với memo, chuyển E ghép `present.pdf`.
- [ ] **12:20–12:50** · Nếu nhóm trình bày, B nói khoảng 45 giây. Nêu quyết định trước, dẫn số nhãn và lỗi làm căn cứ, kết bằng một bài học. Giữ sẵn dòng QC hoặc mã form để trả lời coach.
- [ ] **12:50–13:00** · Xác nhận E có XML v0 của B, bảng sửa pre-label, mã form 2, phiếu QC2, memo và slide 5. Làm exit ticket về F1, flicker và nguồn hợp lệ. Viết retro về chỉ số bất ngờ, quy tắc thay đổi nhiều nhất và điều sẽ làm khác khi chọn dữ liệu.

## Mẫu bàn giao để B dùng trong buổi

### T2 · Bảng kiểm 5 track đầu của `c03` gửi E

Điền kết quả sau khi xem từng track trên CVAT. Với track cần sửa, ghi rõ frame đầu/cuối bị ảnh hưởng và bộ phận đã chỉnh để E đối chiếu được với XML gốc.

| ID gốc | Lớp theo báo cáo | Frame đã kiểm | Kết quả (giữ / sửa / xoá) | Chi tiết hình hoặc thuộc tính đã kiểm, thao tác nếu có |
| --- | --- | --- | --- | --- |
| 0 | `drivable` | | | |
| 1 | `road_curb` | | | |
| 2 | `traffic_light` | | | |
| 3 | `traffic_light` | | | |
| 4 | `traffic_light` | | | |

**Dòng tổng gửi E** · Đã kiểm […] track máy, giữ […], sửa […], xoá […]. Đã thêm […] track máy bỏ sót. Với mỗi track thêm, ghi lớp, ID mới và frame đầu tiên thấy vật.

### T5 · Nội dung form số 2 giao E

| Trường | Nội dung B điền |
| --- | --- |
| Bằng chứng | Mã ca […], clip […], frame […], track/lớp […], ảnh đã được D kiểm quyền riêng tư […]. |
| Quy tắc v0 và bất đồng | Trích câu liên quan […]. B đã gán […]. Người còn lại đã gán […]. Điểm nào trong ảnh hoặc câu chữ khiến hai cách gán khác nhau? […] |
| Quy tắc đề xuất | Khi quan sát được […], người gán thực hiện […]. Kiểm lại bằng cách […]. |
| Ảnh hưởng | […] track thuộc lớp […] trên clip […] cần xem lại nếu coach duyệt. |
| Sau khi gửi | E trả mã form […]. B theo dõi phản hồi […] và bổ sung bằng chứng […] nếu coach yêu cầu. |

### T6 · Số liệu cần có trước khi B ký memo

- [ ] **Từ C, D và E** · D kiểm […] nhãn, E kiểm […] nhãn, trùng […] nhãn, còn N = […] nhãn khác nhau. Tra lại từng lỗi theo `check_id` trong phiếu. Ghi số lỗi nặng […], chính […], nhẹ […] và tỉ lệ lỗi chính […]/N × 100 = […]%.
- [ ] **Từ phần B kiểm** · QCD-25 […] ca, QCD-26 […] ca, QCD-27 […] ca. Với mỗi ca, ghi clip hoặc ảnh liên quan, bằng chứng và tình trạng tại thời điểm chốt.
- [ ] **Từ D và A** · F1 v0 […] → v1 […], kappa […] → […], ID switch […] → […]. Ghi riêng F1 so với team-gold trên `c01` […] và `c02` […] để dùng cho slide.
- [ ] **Từ E** · Guideline đang áp dụng […], form còn chờ […] cùng mã ca […]. Điền quyết định theo bảng thứ tự ở T6 và ghi số liệu hoặc mã form giải thích quyết định.

Thứ tự công việc và người nhận bàn giao theo [lịch phân công nhóm](phan_cong.md). Ngưỡng QC, quy cách dữ liệu và mẫu memo theo mục 3, 6 và 7 của [đề lab](../../../Lab_Day_20.html).
