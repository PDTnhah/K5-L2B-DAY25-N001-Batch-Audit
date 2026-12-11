# Kế hoạch kiểm định · Nhóm N01

## 1. Giả thuyết (≥ 3, mỗi giả thuyết có cách bác bỏ)

- H1: **lo6 lệch cả lô theo trục Z** (đáy box nổi cao hơn mặt đất) vì base trung vị Car = −1.23 so với tham chiếu −1.74, Cyclist −0.89 so với −1.56, Pedestrian −0.85 so với −1.46, tức lệch +0.5 đến +0.6 m ở cả ba class. Bác bỏ nếu mở 3 box (2 Car, 1 Cyclist) thấy đáy box khớp `ctx.ground_z` trong 0.1 m, hoặc nếu độ lệch đo lại < 0.25 m.
- H2: **lo1 chỉ lệch Z ở class thấp (Cyclist, Pedestrian), không phải cả lô** vì Car base = −1.63 (lệch +0.11) nhưng Cyclist = −1.18 (lệch +0.38) và Pedestrian = −1.14 (lệch +0.32). Bác bỏ nếu mở 2 box Cyclist thấy đáy khớp mặt đất (≤ 0.1 m) hoặc nếu Car cũng lệch > 0.25 m khi đo trên nhiều box hơn.
- H3: **lo4 bị lỗi kích thước cả lô ở Car** vì 0% box Car nằm trong Bảng 4.3 (l = 3.54 < min 3.8, w = 1.49 < min 1.7, h = 1.27 < min 1.4) trong khi các lô khác đạt 0.51–0.69. Bác bỏ nếu mở 2 box Car thấy kích thước đo từ LiDAR khớp box, hoặc nếu cờ `E3` chỉ do ngưỡng ±15% quá chặt.
- H4: **lo2 và lo5 không có lỗi cả lô** vì `batch_rule_base` không cờ lô nào. Bác bỏ nếu mở box Car/Cyclist ngẫu nhiên thấy lệch yaw hoặc tâm XY rõ rệt so với các lô khác (loại lỗi script hiện chưa đo).

## 2. Thống kê sẽ tính (script)

| Chỉ số | Theo class | So với | Ngưỡng cảnh báo |
|---|---|---|---|
| Trung vị đáy box (z − h/2) | Car, Truck, Bus, Cyclist, Pedestrian | `REF_BASE` (đáy tham chiếu VF) | lệch > 0.25 m → `L-Z` |
| Trung vị dài, rộng, cao | 5 class | Bảng 4.3 (min, max) | ngoài (min×0.85, max×1.15) → `E3` |
| Tỉ lệ box trong Bảng 4.3 | 5 class | các lô còn lại | < 0.5 → `L-SIZE` |
| Đáy box so với `ctx.ground_z` | từng box | mặt đất quanh box | lệch > 0.3 m → `E2` |
| Tâm box so với tâm điểm trong box | từng box | `ctx.points_in` | lệch > 0.5 m → `L-XY` |
| Tỉ lệ Cyclist quay ngược (yaw lệch > 135° so với Car gần nhất trong 8 m) | Cyclist | `ctx.neighbors` | > 0.3 → `L-YAW` (chỉ là dấu hiệu, phải xem camera ≥ 2 lần) |
| Số điểm trong box | từng box | `ctx.points_in` | < 5 → `E6` |
| Tỉ lệ box bị cảnh báo theo mã E | từng lô | các lô còn lại | dùng để xếp hạng lô đáng mở box |

## 3. Ngân sách 40 lần mở box

| Batch | T1 đã mở | Vòng 2 | Vòng 3 | Dự phòng | Tổng |
|---|---:|---:|---:|---:|---:|
| lo1 | 2 | 3 | 2 | 1 | 8 |
| lo2 | 2 | 3 | 2 | 1 | 8 |
| lo3 | 1 | 2 | 2 | 1 | 6 |
| lo4 | 1 | 3 | 2 | 0 | 6 |
| lo5 | 1 | 2 | 2 | 1 | 6 |
| lo6 | 1 | 3 | 2 | 0 | 6 |
| **Cộng** | **8** | **16** | **12** | **4** | **40** |

Cách rút box: 3 box bị cảnh báo nặng nhất theo mã (ưu tiên `E2` > `E3` > `E6`) + 2 box ngẫu nhiên mỗi lô với seed là mã nhóm, để không chỉ soi box đã bị cảnh báo.

## 4. Khi nào dừng, khi nào kết luận

- Script cảnh báo một lô: mở tối đa 3 box, xem góc nhìn bên và camera để xác nhận trước khi sửa cả lô.
- Coi lô không có lỗi hàng loạt khi 3 box mở ra đều khớp mặt đất/kích thước trong dung sai (0.1 m với Z, ±10° với yaw, 0.2 m với cạnh); vẫn mở ngẫu nhiên 2 box để tránh bỏ sót.
- Kết luận là lỗi hàng loạt khi ≥ 2 trong 3 box mở ra lệch cùng một hướng với cùng một độ lớn (cùng class hoặc cả lô), và độ lệch khớp với số trong `batch_report.json`.
- Không báo lỗi cả lô ở một lô không có lỗi: báo sai thì lô đó 0 điểm chẩn đoán và trừ thêm 1 điểm.

## 5. Thay đổi sau khóa (ghi giờ và lý do)

-
