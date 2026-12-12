# Báo cáo cá nhân · P3 · N001

**Họ và tên** Nguyễn Thị Hương Giang · **MSSV** `202603233` · **Level** K5

| Phần | Kết luận của tôi | Dấu hiệu và việc cần làm tiếp |
| --- | --- | --- |
| T1 · Mốc đối chiếu | Trên `s02f10`, nhóm tính công sửa pre-label theo Day 24 v1 là 9,3 đơn vị so với 21 nếu vẽ lại, tiết kiệm 55,7%. | Day 24 v1 giữ 13 box, sửa 4, xóa 11 và thêm 4 so với pre-label. Phần việc tôi trực tiếp làm ở T1 cần được bổ sung. [Báo cáo T1](../../ket-qua/prelabel_report.md) |
| Vòng 1 · Đọc báo cáo `lo5` | Tôi ưu tiên kiểm Pedestrian. Trong bản gốc, 7/10 box có cờ `E2`, trung vị đáy cao hơn mặt đất ước lượng 0,494 m và 2/10 box đạt Bảng 4.3. | Tôi bàn giao cho P4 ba box `s02f33/p18`, `s05f19/p7` và `s01f18/p12`. Hai box đầu cao hơn mặt đất ước lượng, còn box cuối thấp hơn. Cần kiểm từ góc nhìn bên trước khi dịch cả class theo trục Z. [Báo cáo trước sửa](../../ket-qua/batch_report.json) |
| Vòng 2 · Mở và sửa `lo3`, `lo4` | Tôi sửa trên CVAT ở job 31 và 32, bỏ các box thừa hoặc gán nhầm. Bản hiện có của `lo3` có 99 box, `lo4` có 91 box. | Ở `lo4`, số Car đạt Bảng 4.3 tăng từ 0/135 lên 12/72. Vẫn cần P4 kiểm độc lập trên các box khác và ghi kết quả vào `rechecked`. [Số liệu sau sửa](../../ket-qua/batch_report_sau_sua.json) · [Nhật ký sửa](../../ket-qua/fix_log.csv) |
| Vòng 3 · Xác minh `lo1`, `lo2` | Tôi được phân công xác minh hai lô này. Nhóm chọn Release cho cả hai lô. | Sau sửa `lo1`, độ lệch ngang Car và Cyclist còn khoảng 0,08 m và 0,12 m, hết cờ `L-XY`. Ở `lo2`, chiều cao trung vị của Cyclist tăng từ 1,48 m lên 1,76 m. Đây là kết quả trong nhật ký nhóm. Cần bổ sung frame, ID box và kết quả tôi trực tiếp xác minh. [Phân công](../../TEAM.md) · [Nhật ký sửa](../../ket-qua/fix_log.csv) · [Phán quyết](../../ket-qua/decision.md) |
| Một cảnh báo của script tôi nghi là nhầm | Tôi chưa đề xuất dịch Z đồng loạt cho Pedestrian gốc ở `lo3` theo cờ `L-Z`. | Trung vị đáy thấp hơn tham chiếu 0,27 m, còn trung vị chênh lệch so với mặt đất ước lượng quanh từng box chỉ +0,005 m. Tôi sẽ xem góc nhìn bên ở hai box có `E2` để kiểm mặt đất và độ khớp của đáy. [Báo cáo trước sửa](../../ket-qua/batch_report.json) |
| Một box cần sửa sau khi xem kỹ | Khi chấm QC ở `lo4/s02f27/p6` (`pp_id` 324), tôi đánh `E3` mức chính vì hộp ôm thiếu thân xe. | Hộp có kích thước 3,54 × 1,49 × 1,26 m. Cam01 và LiDAR cho thấy hộp cần được chỉnh theo thân xe. Cần xác nhận thêm quyết định ban đầu của tôi và thao tác sửa thực tế nếu dùng trường hợp này làm ví dụ đổi quyết định. [Kết quả QC](../../ket-qua/qc.csv) |

## Kết quả QC tôi đã ghi

Tôi chấm 8 box ở `lo3` và 8 box ở `lo4`. Ở `lo3`, 7 box đạt và 1 box có lỗi `E6` mức nặng. Tại `s01f33/p1`, cam07 và cam08 cho thấy hộp Pedestrian ôm cụm bảng và bồn cây, còn người đi bộ nằm ngoài hộp. Ở `lo4`, 1 box đạt, 3 box có lỗi `E3` mức chính và 4 box có lỗi nhẹ, gồm 2 `E3` và 2 `E8`. [Phiếu QC](../../ket-qua/qc.csv)

## Tự đối chiếu và kết luận sau phản biện

Tôi vẫn cần kiểm thêm hướng Cyclist ở `lo3`. Bản gốc có 7/17 Cyclist lệch trên 135° so với Car gần nhất. Sau sửa, chỉ 2 Cyclist còn Car đủ gần để so hướng, dưới số mẫu cần để áp dụng luật. Tôi cần xem camera ở các frame khác nhau trước khi kết luận. Sau phản biện, nhóm giữ Release cho `lo3` và Rework cho `lo4`. Bằng chứng cho Rework ở `lo4` 3/8 mẫu QC có lỗi kích thước mức chính và 12/72 Car đạt Bảng 4.3. [Kết luận của nhóm](group_report.md) [Số liệu trước sửa](../../ket-qua/batch_report.json) · [Số liệu sau sửa](../../ket-qua/batch_report_sau_sua.json)

## Exit ticket

1. Lỗi cấp lô có cùng kiểu sai lệch lặp qua nhiều box và nhiều frame. Với `L-SIZE` ở `lo4`, cả 135 Car gốc trong sáu frame đều rộng dưới 1,70 m, với trung vị 1,486 m. Khi một box có cờ `E3`, tôi đối chiếu kích thước hộp với vật thật rồi kiểm các frame khác để xem sai lệch có lặp lại hay không.
2. Ở `lo4`, số Car đạt Bảng 4.3 tăng từ 0/135 lên 12/72. Tôi kiểm ít nhất hai box khác ở các frame khác nhau, dùng góc nhìn từ trên và từ bên để đối chiếu kích thước và độ khớp với thân xe. Tôi giữ phép sửa nếu hộp khớp tốt hơn và vẫn bao đúng vật thật. Nếu hộp khớp kém đi hoặc vật thật bị bỏ sót, tôi đối chiếu bản trước để hoàn tác phần sửa sai. P4 ghi kết quả kiểm độc lập vào `rechecked`.
3. Nếu chỉ còn bảy box đủ điều kiện QC, tôi xem cả bảy, chọn **Hold**, ghi `qc_shortfall` cho lô trong `diagnosis.json` và giữ Hold đến lúc nộp. Nhóm lấy thêm mẫu từ các lô khác để đủ 60. Nếu cả sáu lô cộng lại vẫn thiếu, nhóm chấm hết và ghi số mẫu thực tế vào `decision.md`.
