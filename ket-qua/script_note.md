# Ghi chú script · Nhóm N01

1. Quy tắc đo cả batch bắt được gì, với ngưỡng nào:

- `rule_base` (box → `E2`): đáy box (`z − h/2`) lệch quá **0.3 m** so với `ctx.ground_z` (percentile 5 của vành 0–4 m quanh footprint, chỉ tính khi vành có ≥ 12 điểm và ≥ 12 điểm quanh mức ground ±0.1/+0.15). Bỏ qua (trả `[]`) khi vành quá thưa, nên box xa hoặc bị che không bị đoán bừa.
- `rule_size` (box → `E3`): l, w, h ngoài khoảng Bảng 4.3 nới **±15%** (`min × 0.85`, `max × 1.15`).
- `rule_points` (box → `E6`): ít hơn **5 điểm** LiDAR nằm trong box.
- `batch_rule_base` (lô → `L-Z`): trung vị đáy box **theo từng class** so với `REF_BASE`, chỉ xét class có ≥ 5 box. Ngưỡng **0.25 m** là placeholder trong starter, nhóm giữ nguyên vì dung sai lỗi cài đặt là 0.1 m với Z.
- Chạy baseline trên `data` (6 lô, 6 frame mỗi lô): **516 cờ box**, lô bị cờ lô: lo1, lo3, lo4, lo6 (đều `L-Z`); lo2 và lo5 `L-NONE`.
- Số đọc được: lo6 lệch Z nặng nhất (Car −1.23 vs −1.74, Cyclist −0.89 vs −1.56, Pedestrian −0.85 vs −1.46), lo1 chỉ lệch ở class thấp (Cyclist −1.18 vs −1.56, Pedestrian −1.14 vs −1.46) trong khi Car −1.63 gần đúng, lo4 có **0%** box Car nằm trong Bảng 4.3 (l 3.54, w 1.49, h 1.27) dù chỉ bị `L-Z` nhẹ.

2. Cảnh báo nhầm đã thấy (batch nào, vì sao):

- **`E6` là dương tính giả phổ biến nhất**: lo1 có 18 cờ, khoảng cách median 27.4 m (max 38.4), lo2 có 1 cờ ở 46.2 m. Ít điểm ở khoảng cách đó là do tia LiDAR thưa và vật bị che, không phải box rỗng thật. Rule tự ghi chú điều này trong code. Không nên tính là lỗi khi mở box.
- **`E3` ở Cyclist dày bất thường ở lo2** (8 trong 10 cờ, 22–47 m): Bảng 4.3 cho Cyclist chỉ (1.6–3.5) × (0.5–1.5) × (1.4–2.0), hẹp hơn nhiều so với Car, nên nới ±15% vẫn bắt nhầm box đúng nhưng ngồi dựng hoặc che một phần.
- **`E2` chiếm đa số cờ** (lo1 90, lo2 15, median ~25 m): chỗ nào `ground_z` thấp giả tạo (vành lẫn điểm của vật khác) thì box đúng vẫn bị gắn `E2`. Cần mở box để phân biệt, không tin số lượng.
- **`L-Z` không đồng nghĩa với lỗi cả lô**: ở lo1 chỉ 2 class lệch còn Car đúng, nên khả năng cao là lỗi từng class chứ không phải cả lô bị dịch Z.

3. Thứ script không bắt được và cách nhóm bù bằng cách mở box:

- **Chưa có quy tắc lô cho `L-YAW`, `L-SIZE`, `L-XY`, `L-OTHER`**: hiện chỉ `batch_rule_base` (L-Z). Yaw sai, box bị co giãn, tâm XY lệch đều không được báo ở mức lô. Ví dụ lo4 dù 0% box Car trong bảng 4.3 vẫn không có cờ `L-SIZE`. Bù bằng cách mở box theo kế hoạch và so với Bảng 4.3 bằng tay.
- **`L-Z` chỉ đo trung vị base**, không đo độ phân tán: nếu nửa lô lệch lên và nửa lô lệch xuống, trung vị có thể vẫn gần ref. Bù bằng cách xem phân bố (mở box ở cả box gần nhất và xa nhất).
- **Không so sánh với ground truth**: script chỉ đối chiếu với `REF_BASE` và Bảng 4.3, không có GT của lô. Bù bằng cách so chéo giữa các lô (cùng model nên lô nào lệch khác hẳn thì đáng nghi).
- **Không nhìn ảnh camera**: mọi kết luận đều từ điểm LiDAR. Case Cyclist quay ngược cần xem camera ít nhất 2 lần mới xác nhận, và script chưa có quy tắc `L-YAW` để tính tỉ lệ đó.
- **Cắt bỏ box > 50 m** (`MAX_RANGE`): box ở xa bị loại khỏi cả báo cáo lẫn cờ, nên lỗi hệ thống ở vùng xa không hiện ra.
