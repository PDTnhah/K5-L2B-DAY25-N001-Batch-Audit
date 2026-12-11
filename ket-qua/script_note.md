# Ghi chú script · Nhóm N001

Lệnh: `python src/batch_checks.py data --out ket-qua/batch_report.json --flags ket-qua/flags.csv` (6 lô × 6 frame, bỏ box xa hơn 50 m). Kết quả: **516 cờ box**. Cờ lô: lo1 `L-Z` + `L-XY` · lo2 `L-SIZE` · lo3 `L-Z` + `L-YAW` · lo4 `L-Z` + `L-SIZE` · lo5 `L-SIZE` · lo6 `L-Z` + `L-YAW`.

## 1. Quy tắc đo cả batch bắt được gì, với ngưỡng nào

**Luật cho từng box** (giữ từ Day 24):

| Luật | Mã | Ngưỡng |
|---|---|---|
| `rule_base` | E2 | đáy box (`z − h/2`) lệch `ctx.ground_z` > 0.3 m; bỏ qua khi vành mặt đất quanh box quá thưa |
| `rule_size` | E3 | l, w hoặc h ngoài Bảng 4.3 nới ±15 % |
| `rule_points` | E6 | < 5 điểm LiDAR trong box |

**Luật cho cả lô:** mọi luật đều tính theo từng class và bỏ qua class có dưới 5 box. Lô không bị cờ vẫn ghi đủ số đo vào `evidence` của mục `L-NONE`, và script in bảng so sánh mọi luật trên mọi lô, để vòng 1 so được lô này với các lô khác.

| Luật | Mã | Đo gì | Ngưỡng | Bắt được |
|---|---|---|---|---|
| `batch_rule_base` | L-Z | trung vị đáy box so với `REF_BASE` | > 0.25 m | lo6 cả 3 class: Car −1.23 / −1.74, Cyclist −0.89 / −1.56, Pedestrian −0.85 / −1.46 (nâng 0.5–0.7 m) · lo1: Cyclist −1.18, Pedestrian −1.14, còn Car −1.63 thì đúng · lo4: Cyclist −1.14 · lo3: Pedestrian −1.73 (n = 7) |
| `batch_rule_size` | L-SIZE | trung vị l, w, h so với chuẩn (Car: 4.42 × 1.80 × 1.55 theo README; class khác: trung vị các lô còn lại) và tỉ lệ box nằm trong Bảng 4.3 | lệch > 15 %, **hoặc** < 50 % box trong bảng **và** thấp hơn các lô khác ≥ 30 điểm % | lo4 Car: 3.54 × 1.49 × 1.27, 0 % trong bảng (các lô khác 57 %), hệ số sửa `scale` l / w / h = 1.25 / 1.21 / 1.22 · lo2 Cyclist: h 1.48 so với 1.75, 53 % trong bảng (các lô khác 97 %), `scale_h` 1.19 · lo5 Pedestrian: 20 % trong bảng (các lô khác 67 %, n = 10) |
| `batch_rule_center` | L-XY | độ dịch (sx, sy) giữa tâm box và tâm điểm của vật. Điểm LiDAR luôn dồn về phía cảm biến, nên script khớp `lệch = (sx, sy) + kéo × r` theo bình phương tối thiểu (r: hướng từ cảm biến tới box) để tách phần dịch thật khỏi phần lệch do cảm biến. Điểm lấy trong footprint nới 0.5 m, từ mặt đất + 0.2 m tới đỉnh box; box lệch khỏi đường khớp > 0.6 m bị loại một lần | (sx, sy) cách trung vị các lô khác > 0.3 m; class phải có ở ≥ 2 lô khác | lo1 Car (0.26; −0.28) so với (0.06; −0.01) → lệch 0.35 m · lo1 Cyclist (0.14; −0.33) so với (−0.03; −0.05) → lệch 0.33 m · gợi ý sửa `--dx -0.2 --dy 0.28` · các lô sạch có độ dịch ≤ 0.15 m |
| `batch_rule_yaw` | L-YAW | tỉ lệ Cyclist lệch yaw > 135° so với Car gần nhất trong 8 m | > 0.30, cần ≥ 5 Cyclist có Car gần | lo3: 7 / 17 = 0.41 · lo6: 10 / 27 = 0.37 (các lô khác: trung vị 0.23). Đây chỉ là dấu hiệu, phải xem camera ≥ 2 box |
| `batch_rule_ecodes` | L-OTHER | tỉ lệ box bị E2, E3, E6 theo class, để xếp hạng lô | chỉ cờ khi tỉ lệ E6 cao hơn trung vị các lô khác > 25 điểm % | không lô nào bị cờ. Hai số khớp với cờ ở trên: E2 của Car ở lo6 là 0.71 (lô khác 0.12–0.36), E3 của Car ở lo4 là 0.36 (lô khác ≤ 0.02) |

**Ngưỡng khác `audit_plan.md`** (cần ghi vào mục 5 của kế hoạch):
- `L-XY`: kế hoạch ghi 0.5 m đo bằng `points_in`. Script dùng 0.3 m sau khi tách phần lệch do cảm biến, vì ở các lô sạch độ dịch còn lại ≤ 0.15 m.
- `L-SIZE`: thêm điều kiện lệch trung vị > 15 % và điều kiện thấp hơn các lô khác ≥ 30 điểm %. Lý do: Car chỉ khoảng 55 % nằm trong Bảng 4.3 ở mọi lô (xem mục 2).

## 2. Cảnh báo nhầm đã thấy (batch nào, vì sao)

- **L-XY khi chưa tách phần lệch do cảm biến:** trung vị dx của Car ở lo2 là 0.45 m so với 0.15 m ở các lô khác, nên lo2 bị cờ. Sau khi khớp, độ dịch của lo2 chỉ còn (0.10; −0.06), tức là sạch. Phần kéo về phía cảm biến là khoảng 0.9 m với Car và khoảng 0.1 m với Cyclist và Pedestrian. Trung vị dx thô vì vậy phụ thuộc vào chỗ xe nằm quanh cảm biến trong từng lô, không phản ánh lỗi.
- **Car nằm trong Bảng 4.3 thấp ở mọi lô:** tỉ lệ là 0.57 / 0.51 / 0.61 / 0.69 / 0.53 ở lo1, lo2, lo3, lo5, lo6, và trung vị l của Car khoảng 4.0 m (chuẩn 4.42). Đây là lệch chung của model, cần ghi vào báo cáo lỗi model, không phải lỗi riêng của lô. Nếu dùng ngưỡng tuyệt đối thì cả 6 lô đều bị cờ `L-SIZE`.
- **lo3 `L-Z`:** cờ chỉ đến từ 7 Pedestrian (−1.73 so với −1.46); Car −1.72 và Cyclist −1.55 đều khớp. Đáy trung vị của Pedestrian dao động từ −0.85 đến −1.73 giữa các lô, mỗi lô chỉ 5–13 box. Mẫu nhỏ nên đây nhiều khả năng là nhầm: mở ≤ 2 box Pedestrian trước khi kết luận.
- **Cờ phụ ở lo2 `L-SIZE`:** l của Pedestrian là 0.72 so với 0.88 (−18 %), nhưng 100 % box vẫn nằm trong Bảng 4.3. Chiều dài của người đi bộ phụ thuộc tư thế, nên đây không phải lỗi lô. Cờ chính của lo2 là Cyclist.
- **Pedestrian ở lo5 (n = 10) và lo6 (n = 5):** l trung vị 0.98 và 0.95 vượt mức tối đa 0.9 của bảng, nhưng mẫu nhỏ. lo6 không bị cờ vì chỉ thấp hơn các lô khác 27 điểm %.
- **`L-YAW` ở lo3 và lo6** (0.41 và 0.37 so với 0.23): một Cyclist đi cạnh xe chạy ngược chiều có thể quay ngược hợp lệ, nên tỉ lệ nền khác 0. Cần xem camera mới kết luận được.
- **E6 là dương tính giả phổ biến nhất:** lo1 có 18 cờ, khoảng cách trung vị 27.0 m; các lô khác có 1–10 cờ, trung vị 27–46 m. Ít điểm ở khoảng cách đó là do tia LiDAR thưa hoặc vật bị che, không phải box rỗng. Riêng các cờ E6 gần cảm biến (lo1 có cờ ở 10.8 m) thì đáng mở.
- **E2 chiếm đa số cờ box** (lo6 135, lo1 90, lo5 61, lo4 52, lo3 47, lo2 15). Chỗ nào `ground_z` lẫn điểm của vật khác thì box đúng vẫn bị cờ. Chỉ dùng tỉ lệ E2 để so giữa các lô, không đếm từng box như lỗi.
- **Sửa lại nhận định cũ về E3 của Cyclist ở lo2** (8 cờ, 22–43 m): bản ghi chú trước coi đây là cảnh báo nhầm. Số mới cho thấy ngược lại: h trung vị 1.48 so với 1.75, và 10 / 30 Cyclist cao dưới 1.4 m, trong khi lo3 là 0 / 38 và lo5 là 0 / 49. Như vậy đây nhiều khả năng là lỗi cả lô (h của Cyclist bị co), cần mở box để xác nhận.

## 3. Thứ script không bắt được và cách nhóm bù bằng cách mở box

- **E4 (sai class), E5 (thiếu box), E8 (che sai):** script không có luật nào. Bù: mỗi lần mở box đều xem camera và nhìn quanh box tìm vật chưa có nhãn (ở T1, model bỏ sót 2 Bus, 1 Pedestrian, 1 Cyclist trên s02f10); mở thêm 2 box ngẫu nhiên mỗi lô theo kế hoạch.
- **E6 thật (box ma):** `rule_points` không phân biệt được box ma với vật ở xa. Bù: ưu tiên mở box E6 ở gần hơn 25 m.
- **`L-YAW` chỉ xét Cyclist so với Car:** script không thấy khi cả class Car hoặc Truck bị lật, vì vị trí tương đối giữa các xe không đổi. Pedestrian không được xét. Lô có ít Cyclist gần Car thì không được chấm (lo2 chỉ có 3). Bù: khi mở box, xem camera để kiểm hướng đầu xe trên ít nhất 2 Car mỗi lô.
- **Lỗi chung của model:** `L-XY`, `L-YAW` và một phần `L-SIZE` so lô này với các lô khác, nên lỗi mà cả 6 lô cùng mắc thì không hiện ra. Bù: đối chiếu thêm với `REF_BASE` và Bảng 4.3, rồi ghi vào báo cáo lỗi model (ví dụ l của Car khoảng 4.0 m ở mọi lô).
- **`L-XY` bỏ sót hai trường hợp:** độ dịch < 0.3 m (độ nhiễu khoảng 0.15 m), và class không có ở ít nhất 2 lô khác. Truck chỉ có ở lo2 (n = 8), Bus chỉ có 2 box, nên hai class này không bao giờ được chấm.
- **`L-Z` chỉ so với `REF_BASE`:** chưa có luật cấp lô so đáy box với mặt đất thật quanh box (`batch_rule_ground`). Vì vậy script không phân biệt được lỗi model với chỗ đường dốc hoặc `REF_BASE` không hợp cảnh. Bù: mở box, xem từ bên để so đáy box với mặt đất.
- **Chỉ đo trung vị:** nếu nửa lô lệch lên và nửa lô lệch xuống thì trung vị vẫn gần chuẩn. Bù: mở cả box gần nhất và xa nhất.
- **Class dưới 5 box bị bỏ qua** (Bus ở lo2 có 2 box; Pedestrian ở lo4 và lo6 vừa đủ 5), và box xa hơn 50 m bị loại khỏi cả báo cáo lẫn cờ.
- **Script không nhìn ảnh camera:** mọi số đều lấy từ điểm LiDAR. `L-YAW` phải xem camera ≥ 2 box mới được kết luận.
