# Quyết định · Nhóm N001

Seed rút mẫu QC: `random.seed("N001")` (mã nhóm, để ai rút lại cũng ra cùng danh sách).

## Phán quyết theo lô

Phán quyết lấy theo kết quả QC 60 box (`qc.csv`), không chỉ theo cờ của script.

| Lô | Cờ sau sửa | QC: n | nặng | chính | Tỉ lệ lỗi chính | Lặp nhiều nhất | Phán quyết | Nguyên nhân gốc |
| --- | --- | ---: | ---: | ---: | ---: | --- | --- | --- |
| lo1 | L-Z | 13 | 1 | 2 | 0.231 | E6 2/13 | Release | model |
| lo2 | L-SIZE | 9 | 0 | 4 | 0.444 | E3 2/9 | Release | model |
| lo3 | L-SIZE | 8 | 1 | 0 | 0.125 | E6 1/8 | Release | model |
| lo4 | L-SIZE | 8 | 0 | 3 | 0.375 | E3 3/8 | **Rework** | model |
| lo5 | L-SIZE | 10 | 1 | 1 | 0.2 | E6 1/10 | Release | model |
| lo6 | L-YAW | 12 | 3 | 1 | 0.333 | E6 3/12 | Release | model |

## Lý do

- **lo4 là Rework.** 3/8 box QC bị `E3` (kích thước thiếu), và chỉ 16,7 % box Car nằm trong Bảng 4.3 (tham chiếu 57,7 %). Lỗi nằm ở cả ba chiều chứ không phải lệch nhỏ, nên phải làm lại phần kích thước chứ không chỉnh tay được.
- **Các lô còn lại là Release** vì tỉ lệ lỗi chính thấp (lo3 0,125; lo5 0,2; lo1 0,231; lo6 0,333; lo2 0,444) và lỗi lặp lại chủ yếu là `E6` ở box xa, phần lớn do điểm LiDAR thưa chứ không phải box ma thật.
- **Nguyên nhân gốc là model** ở cả 6 lô: độ lệch cùng chiều ở mọi lô (400/516 cờ là `E2` đáy box cao hơn mặt đất), không phải lỗi cảm biến (lỗi cảm biến thường lệch ngẫu nhiên hai chiều) hay quy trình.

## Điểm còn để mở

- **lo2 `s04f12 p17`**: trong CVAT đã đổi Truck → Car nhưng `lo2_fixed.json` vẫn ghi Truck. Sửa bây giờ sẽ đổi `lot_sha256` và phải rút mẫu QC lại, nên nhóm giữ nguyên và ghi nhận `E4`.
- **`E6` ở box xa**: chưa phân biệt được box ma thật với vật bị che thưa điểm.

## QC

Đã chấm đủ 60 box (lo1 13, lo2 9, lo3 8, lo4 8, lo5 10, lo6 12), đủ mốc 8 box mỗi lô, mẫu rút bằng seed `N001` trên bản cuối `ket-qua/lo<n>_fixed.json`.
