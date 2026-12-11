# Báo cáo lỗi model · Nhóm N001

## 1. Tóm tắt

Cả 6 lô đều có lỗi model, nặng nhất là **lệch đáy box so với mặt đất**: 400 trên 516 cờ trong `flags.csv` là `E2`, và ở mọi lô đáy box trung vị đều **cao hơn** mặt đất tham chiếu (lo1 Car −1.62 so với −1.74, lo6 Car −1.23 so với −1.74 lúc trước sửa). Kiểu lỗi thứ hai là **kích thước Car nhỏ hơn thực tế**: lo4 chỉ 16,7 % box Car nằm trong Bảng 4.3 (lo2 50,8 %, lo5 69,1 %). Kiểu thứ ba là **hướng Cyclist**: lo6 có 27 Cyclist gần Car và 10 trong số đó quay ngược (tỉ lệ 0,37 so với ngưỡng 0,30, các class khác 0,194). Nhóm đã sửa đáy box và kích thước ở nhiều lô (`fix_log.csv` 25 dòng), nhưng sau sửa lo2, lo3, lo4, lo5 vẫn còn cờ `L-SIZE` và lo6 vẫn còn `L-YAW`.

## 2. Lỗi theo class × khoảng cách × batch

Số box bị gắn cờ trong `flags.csv` (516 dòng), khoảng cách ngang tính từ tâm box tới gốc LiDAR.

| Batch | Class | < 15 m | 15–30 m | 30–50 m | Nguồn số |
|---|---|---:|---:|---:|---|
| lo1 | Car | 11 | 25 | 27 | `flags.csv` + `prelabel.json` |
| lo1 | Cyclist | 7 | 23 | 9 | `flags.csv` + `prelabel.json` |
| lo1 | Pedestrian | 0 | 4 | 4 | `flags.csv` + `prelabel.json` |
| lo2 | Car | 1 | 3 | 4 | `flags.csv` + `prelabel.json` |
| lo2 | Cyclist | 0 | 8 | 5 | `flags.csv` + `prelabel.json` |
| lo2 | Pedestrian | 1 | 0 | 2 | `flags.csv` + `prelabel.json` |
| lo2 | Truck | 0 | 1 | 0 | `flags.csv` + `prelabel.json` |
| lo2 | Bus | 0 | 0 | 1 | `flags.csv` + `prelabel.json` |
| lo3 | Car | 4 | 7 | 24 | `flags.csv` + `prelabel.json` |
| lo3 | Cyclist | 4 | 5 | 6 | `flags.csv` + `prelabel.json` |
| lo3 | Pedestrian | 0 | 1 | 2 | `flags.csv` + `prelabel.json` |
| lo4 | Car | 25 | 36 | 32 | `flags.csv` + `prelabel.json` |
| lo4 | Cyclist | 3 | 10 | 1 | `flags.csv` + `prelabel.json` |
| lo4 | Pedestrian | 0 | 0 | 3 | `flags.csv` + `prelabel.json` |
| lo5 | Car | 8 | 21 | 17 | `flags.csv` + `prelabel.json` |
| lo5 | Cyclist | 3 | 9 | 6 | `flags.csv` + `prelabel.json` |
| lo5 | Pedestrian | 3 | 4 | 3 | `flags.csv` + `prelabel.json` |
| lo6 | Car | 30 | 35 | 34 | `flags.csv` + `prelabel.json` |
| lo6 | Cyclist | 9 | 25 | 6 | `flags.csv` + `prelabel.json` |
| lo6 | Pedestrian | 0 | 2 | 2 | `flags.csv` + `prelabel.json` |

Không box nào bị gắn cờ ở khoảng cách ≥ 50 m, tức là lỗi tập trung trong phạm vi điểm LiDAR còn dày. Theo mã: `E2` 400, `E3` 66, `E6` 50.

## 3. Nguyên nhân gốc

| Batch | Nguyên nhân (nhãn / model / cảm biến / quy trình) | Bằng chứng |
|---|---|---|
| lo1 | model | `median_base_car` −1.622 so với tham chiếu −1.74 (n=142), `median_base_cyclist` −1.463 so với −1.56 (n=69) — cả ba class lệch cùng chiều lên trên |
| lo2 | model | chỉ 50,8 % box Car nằm trong Bảng 4.3 (n=61), `median_l_car` 4.386, `median_h_truck` 1.957 với `scale_w_truck` 1.237 so với tham chiếu |
| lo3 | model | `inside_4_3_car` 0.714 sau sửa; trước sửa bị `L-YAW` |
| lo4 | model | `inside_4_3_car` 0.167 (n=72) so với tham chiếu 0.577, `median_l_car` 3.832, `median_h_car` 1.422 — Car bị thu nhỏ |
| lo5 | model | `inside_4_3_car` 0.691, còn 3 cờ `E6` trên Pedestrian ở lo5 (cột điểm cao ~3.3 m, camera không thấy người) |
| lo6 | model | `reversed_ratio_cyclist` 0.37 (10/27) so với ngưỡng 0.30, các class khác 0.194; đáy box Car trước sửa +0.51 m so với tham chiếu |

Không lô nào quy về `cảm biến`: cả 400 cờ `E2` đều lệch cùng chiều lên trên, trong khi lỗi cảm biến thường lệch ngẫu nhiên hai chiều.

## 4. So với Day 24

Day 24 nhóm làm nhãn 2D/panoptic, lỗi người gán tập trung ở chỗ bỏ sót vật và gán sai class khi vật bị che. Ở Day 25 lỗi chuyển sang **hình học 3D có hệ thống** (đáy box, kích thước, hướng) vì pre-label 3D đến từ model chứ không từ người. Điểm giống nhau: cả hai ngày đều sai ở vật xa và vật bị che, và đều khó phát hiện nếu chỉ nhìn ảnh camera mà không xem point cloud.

## 5. Chưa xem

- **Khoảng cách ≥ 50 m**: chưa có box nào bị gắn cờ nên nhóm chưa soi; chưa kết luận được là không có lỗi hay là script không bắt được vì điểm quá thưa.
- **Truck và Bus**: quá ít box (lo2 8 Truck, 2 Bus) nên chưa đủ mẫu để nói về lỗi theo class.
- **`E6` trên vật thật**: 50 cờ `E6` chưa được mở hết để phân biệt box ma với vật bị che thưa điểm; đây là cảnh báo nhóm cho là có thể **nhầm** ở khoảng cách xa.
- **`occluded`**: script luôn thấy pre-label để `occluded = 0`, nên lỗi `E8` không được kiểm.
