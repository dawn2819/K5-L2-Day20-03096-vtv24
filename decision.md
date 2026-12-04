# Memo quyết định bàn giao (`decision.md`)

*(B — Vũ Văn Đằng giữ khung dữ liệu & `QCD-25..27` đã kiểm trước trong `reports/qcd_audit_b.md`; các ô `[Chờ T6]` sẽ điền bằng số đo thực ngay khi có `qc2_sheet.csv` `N>=60` và IAA `v1` lúc 12:10 — xóa phần hướng dẫn này khi chốt bản cuối)*

```text
Nhóm: vtv24 (teamA)   Guideline: v1   Ngày: 04/12/2026   Dữ liệu: 10 clip / 200 frame (0 tự quay, 0 dashcam người thân, 10 Creative Commons — cùng 1 video gốc -dmbiBVPVZg)
Mẫu kiểm: [Chờ D/E >= 60] nhãn (≥ 60) · lỗi nặng: [Chờ QC2] · lỗi chính: [Chờ QC2]% · lỗi nhẹ: [Chờ QC2]% · lỗi dữ liệu (QCD): 0 QCD-25 thiếu nguồn / 0 QCD-27 / cảnh báo unique_videos=1; QCD-26 chờ D ký duyệt ảnh
Đồng thuận (2 overlap clip): F1 v0 B-C c01=0.291, c02=0.500 [chờ A-B, A-C] → [Chờ v1], kappa 0.596 [B-C c01] → [Chờ v1], ID switch 1/0 [B-C] → [Chờ v1]
Quyết định: [Chờ T6: Release / Hold / Rework] — lý do: [Chờ đủ N>=60, lỗi QC2, trạng thái Form và quyết định của coach về cảnh báo unique_videos=1]
Rủi ro còn lại: (1) 10/10 clip lấy từ cùng 1 video YouTube (-dmbiBVPVZg, CC BY), không có clip ban đêm/trời mưa; (2) 10/10 clip có biển số/mặt người cần kiểm che mờ trước khi công khai; [bổ sung thêm rủi ro v1/Form ở T6]
```

---

## Bảng rà soát quy tắc quyết định (xét đúng thứ tự 1 → 5)

1. [ ] Mẫu kiểm trong `qc2_sheet.csv` đạt `≥ 60` nhãn khác nhau từ clip riêng? *(Chưa đủ — chờ D/E kiểm ở T6 và tổng hợp bằng `code/qc2_summary.py`)*
2. [ ] Có `≥ 1` lỗi **nặng** không? *(`QCD-25`: đủ 10/10 dòng nguồn `CC BY`, 0 thiếu trường bắt buộc; có cảnh báo `unique_videos=1` chờ xác nhận coach; chờ kiểm thêm phần nhãn ở `qc2_sheet.csv`)*
3. [ ] Tỉ lệ lỗi **chính** vượt `5%` số nhãn đã kiểm không? *(`QCD-26`: 0/10 clip dính GPS, đã che mờ 2 ảnh Form #2; chờ kết quả `qc2_sheet.csv` ở T6)*
4. [ ] Còn ca/form nào chưa rõ đang chờ coach duyệt (`Need info`) không? *(Chờ kết quả Form ở T5)*
5. [ ] Nếu không vướng các mục 1–4 → **`Release`**.

*(Ghi chú đã kiểm sẵn cho T6: `QCD-27` = **0 lỗi** trên 200/200 JPG `1280×720`, xem chi tiết tại [reports/qcd_audit_b.md](reports/qcd_audit_b.md).)*
