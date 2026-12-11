# Báo cáo cá nhân · Trần Trọng Thái

- MSSV: 202604065 (ghi trên LMS: 2A202604065)
- Mã vai: P1
- Nhóm: N001 · Lớp K5
- Phần việc: vòng 1 đọc báo cáo script cho lo1, lo2; vòng 2 mở box và sửa lo6; vòng 3 xác minh lo5

## Phần việc đã làm

| Chặng | Việc | Bằng chứng |
| --- | --- | --- |
| T2 | Viết kế hoạch kiểm định, 4 giả thuyết có cách bác bỏ bằng số, chia ngân sách 40 lượt cho 6 lô | `ket-qua/audit_plan.md` |
| T3 | Chạy `batch_checks.py` trên 6 lô, đọc báo cáo, ghi chỗ bỏ sót và cảnh báo nhầm | `ket-qua/script_note.md`, `batch_report.json`, `flags.csv` |
| T4 vòng 1 | Đọc báo cáo script cho lo1 và lo2 | lo1 `L-Z` (Cyclist −1.18 so với −1.56), lo2 `L-NONE` |
| T4 vòng 2 | Mở box và sửa lo6 trên CVAT, đặt roll/pitch = 0 cho một cuboid nghiêng, xuất tệp đã sửa | `ket-qua/lo6_fixed.json`, `audit_log.csv` (39 lượt), `fix_log.csv` |
| T4 sau sửa | Chạy lại báo cáo trên tệp đã sửa | `batch_report_sau_sua.json`: 379 cờ (trước 516), lo6 hết cờ lô |

## Phiếu cá nhân

| Phần | Kết luận của tôi | Dấu hiệu tôi nhìn thấy | Cần xem thêm gì, làm gì tiếp |
| --- | --- | --- | --- |
| T1 · Frame đo mốc đối chiếu | Pre-label tiết kiệm công nhưng lệch có hệ thống ở class thấp | Base trung vị lo1: Car −1.62 (lệch +0.12) nhưng Cyclist −1.18 (+0.38), Pedestrian −1.14 (+0.32) | So với `ground_z` từng box, không chỉ trung vị |
| Lô của tôi ở vòng 1 | lo1 lỗi Z ở class thấp, không phải cả lô; lo2 không có lỗi cả lô | lo1 có cờ `L-Z`; lo2 `L-NONE` nhưng chỉ 51% box Car và 53% box Cyclist nằm trong Bảng 4.3 | Script chưa có quy tắc `L-SIZE` nên lo2 có thể có lỗi kích thước mà không bị báo |
| Lô của tôi ở vòng 2 | lo6 lệch cả lô theo Z, đã sửa | Base trung vị lo6: Car −1.23 (lệch +0.51), Cyclist −0.89 (+0.67); sau sửa Car −1.78 (−0.04) | Cyclist còn lệch +0.14 m, nên xem lại |
| Lô của tôi ở vòng 3 | Chưa làm | Không có bản ghi mở box nào cho lo5 trong `audit_log.csv` | Cần mở ≥ 2 box lo5; ngân sách chỉ còn 1 lượt |
| Một cảnh báo của script mà tôi cho là nhầm | `E6` (ít hơn 5 điểm trong box) | lo1 có 18 cờ `E6`, khoảng cách trung vị 27.4 m, xa nhất 38.4 m; lo2 có 1 cờ ở 46.2 m | Ở khoảng cách đó tia LiDAR thưa và vật bị che, không phải box rỗng |
| Một box tôi định giữ nguyên nhưng xem kỹ lại phải sửa | Cuboid ở `s05f41` bị nghiêng nhẹ | roll −0.0096 rad (−0.55°), pitch −0.00034, không hiện trên giao diện, chỉ thấy qua API | Đặt roll = pitch = 0 rồi xuất lại tệp |

Một điều tôi đổi hoặc vẫn còn phân vân sau khi tự đối chiếu: tôi đổi ý về lo6. Ban đầu `L-Z` nhìn như lỗi của vài class, nhưng base trung vị của **cả 6 frame** đều nằm quanh −1.02 đến −1.29 so với tham chiếu −1.46 đến −1.74, tức cả lô bị nâng lên chứ không phải lỗi lẻ. Tôi vẫn phân vân chuyện số box lo6 giảm từ 192 xuống 89 sau khi sửa: nếu phần lớn box bị xoá là box ma thì tốt, nhưng nếu có box thật bị xoá nhầm thì công sửa tăng và mất điểm.

## Exit ticket

**1. Lỗi cả lô của lô khác lỗi một box thế nào? Nêu một mã `L-*` và một số đo đủ để người khác xác minh.**

Lỗi một box là một hình hộp sai riêng nó: đáy lệch mặt đất, kích thước ngoài bảng, ít điểm. Lỗi cả lô là cả một class hoặc cả lô lệch cùng một hướng với cùng một độ lớn, nên phải đo trên **trung vị của cả lô** chứ không phải từng box. Ví dụ `L-Z` của lo6: trung vị đáy box Car là −1.23 m trong khi đáy tham chiếu là −1.74 m, lệch +0.51 m, và Cyclist −0.89 so với −1.56 (lệch +0.67), Pedestrian −0.85 so với −1.46 (lệch +0.61) — ba class lệch cùng chiều, cùng độ lớn, nên là lỗi cả lô. Người khác xác minh bằng `python src/batch_checks.py data` và đọc mục `median_base_*` trong `batch_report.json`.

**2. Sau một phép sửa, bằng chứng nào cho bạn giữ hay hoàn tác? Nêu một chỉ số trước và sau sửa, và cách xác minh trên box khác.**

Bằng chứng để giữ là chỉ số tiến về tham chiếu mà không làm xấu chỉ số khác. Với lo6: trung vị đáy box Car **trước −1.23 m, sau −1.784 m**, tham chiếu −1.74 m; tỉ lệ box Car nằm trong Bảng 4.3 giữ nguyên 0.53 → 0.56, và số cờ box giảm 516 → 379. Nếu chỉ số xấu đi thì tôi hoàn tác bằng cách giữ bản thử trong `local/` và không thay tệp trong `ket-qua/`. Cách xác minh trên box khác: mở ít nhất 2 box ngoài nhóm đã sửa, so `z − h/2` với `ctx.ground_z` của chính frame đó, kèm góc nhìn bên và ảnh camera.

**3. Nếu lô sau sửa chỉ còn 7 box đủ điều kiện QC, nhóm chọn quyết định gì và ghi ở đâu?**

Chọn **Hold**, và ghi `qc_shortfall` trong `ket-qua/diagnosis.json` kèm lý do có số, ví dụ `"qc_shortfall": "Còn 7 box trong bán kính 50 m sau sửa"`. Mẫu QC lấy hết box của lô đó và bù từ lô khác cho đủ 60 box tổng; nhóm giữ Hold đến lúc nộp, và nếu Hold là phán quyết cuối thì phải điền `root_cause` (một trong `nhãn`, `model`, `cảm biến`, `quy trình`). Số thực tế cũng được ghi vào `ket-qua/decision.md` cùng seed rút mẫu.
