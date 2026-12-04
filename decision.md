# Quyết định kiểm tra lô · B (Vũ Văn Đằng, 2A202603046)

```text
Nhóm: vtv24 · Guideline: v1 nội bộ (R1/R2 theo review D) · Ngày: 04/12/2026 · Dữ liệu: 10 clip / 200 frame (10 clip Creative Commons, cùng 1 video gốc)
Mẫu kiểm: 60 nhãn khác nhau trên clip riêng (67 dòng, 7 kiểm trùng) · lỗi nặng: 0 · lỗi chính: 13/60 = 21,67% · lỗi nhẹ: 7/60 = 11,67% · QCD-25: 0 thiếu nguồn, QCD-27: 0; QCD-26 cần duyệt ảnh nộp
Đồng thuận trên 2 clip overlap, cặp B–C: F1 v0 = 0,396; kappa v0 = 0,596 (chỉ c01); ID switch v0 = 1 · v1 chưa đo vì thiếu bản ann3 v1 của C; chưa có team-gold
Quyết định: REWORK · lỗi chính 21,67% vượt ngưỡng 5%; sửa các nhãn lỗi, kiểm lại mẫu và đo B–C v1 trước khi bàn giao
Rủi ro còn lại: 10 clip từ 1 video gốc trái yêu cầu 10 video khác nhau; R1/R2 mới chốt nội bộ, chưa có mã Form lớp được coach duyệt; ảnh slide/form cần D xác nhận đã che mặt, biển số, GPS
```

## Căn cứ và việc cần sửa

- Phiếu [QC2](qc2_sheet.csv) có 33 dòng của E, 17 dòng của D và 17 dòng B kiểm. B kiểm thêm 10 track `c09` bằng XML 20 frame, ba ảnh mẫu f00/f09/f19 và `check_tracks.py`. B kiểm lại 7 nhãn `c05/c06` sau bản v1. Công cụ [tổng hợp](code/qc2_summary.py) loại 7 dòng trùng và cho N = 60, 13 lỗi chính, 7 lỗi nhẹ.
- Lỗi chính vượt ngưỡng ngay cả trước phần kiểm bổ sung. Quy tắc ở đề lab yêu cầu **Rework** khi tỉ lệ lỗi chính > 5%. Sau khi sửa nhãn phải kiểm lại mẫu trên bản cuối.
- `c05` và `c06` thiếu các lane đã bỏ do đường vẽ cũ không bám vạch sơn. Polygon `drivable` của B vẫn phủ lên xe dù cờ `occluded` đã tắt. Track `crosswalk` ở `c05` thực ra phủ lên các mũi tên trên đường trong f08–f17, nên B đã xóa nhãn sai đó khỏi v1. B cần sửa hình `drivable` và gán bổ sung lane khi thấy vạch thật.
- `c09` v1 có cảnh báo QCV-23 trên các track 0, 1, 2, 3, 9 trong mẫu B kiểm. D phụ trách sửa clip này.
- Form #2 cũ của B đề xuất kéo polygon qua xe và bật `occluded`. Đề xuất đó trái R1. Dùng bản R1/R2 đã ghi trong [guideline v1](guideline_v1.md) khi gửi form chính thức. Trong [edge case](edge_cases.csv), R1/R2 có mã nội bộ và trạng thái chưa gửi Form lớp.
- Đồng thuận v1 và so với team-gold sẽ được điền khi C nộp `ann3` v1 và nhóm chốt team-gold. Không dùng số v0 thay cho v1.
