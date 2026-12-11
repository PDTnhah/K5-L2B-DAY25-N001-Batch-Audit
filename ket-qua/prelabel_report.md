# Pre-label có tiết kiệm công không · Nhóm N001

Frame Day 24 đã đo: s02f10 · bản CSV sau khi sửa: `local/t1_final.csv` (CVAT job 51) · Day 24 v1: `local/day24_v1.csv` (= `ket-qua/snapshots/r2_L2_K2.csv` của Day 24) · lệnh: `python scripts/prelabel.py cost … --frame s02f10`

| So sánh | Giữ nguyên | Sửa | Xóa | Thêm | Công sửa (0,3·xóa + 1·thêm + 0,5·sửa) |
|---|---:|---:|---:|---:|---:|
| pre-label → bản bạn sửa | 27 | 1 | 0 | 0 | 0,5 |
| pre-label → Day 24 v1 | 13 | 4 | 11 | 4 | 9,3 |
| bản bạn sửa → Day 24 v1 | 14 | 3 | 11 | 4 | 8,8 |

Vẽ mới toàn bộ tốn 1 × số box. Sửa pre-label tiết kiệm được: trên bản tôi sửa (job 51, 10 box đầu theo `pp_id`), công sửa chỉ 0,5 so với 28 nếu vẽ mới, tức tiết kiệm 98,2 %. Con số này lạc quan vì tôi chỉ soi 10/28 box. So với Day 24 v1 (21 box), đi từ pre-label tốn 9,3 thay vì 21, tức **tiết kiệm 55,7 %**; sau khi tôi sửa vẫn còn cách v1 8,8. Phần lệch còn lại gần như toàn bộ nằm ngoài 10 box đầu: 11 box rác (đều score < 0,61) mà v1 xóa, và 4 vật model bỏ sót (2 Bus, 1 Pedestrian, 1 Cyclist).

Trong 10 box đã soi, tôi chỉ sửa `p3` (hạ đáy 0,30 m, h 1,62 → 1,91 m), gần với bản v1 (hạ 0,26 m, h 1,87 m), nên số box cần sửa so với v1 giảm từ 4 xuống 3. Tôi cũng hạ đáy 8 box khác thêm 0,07–0,16 m; các chỉnh này dưới ngưỡng sửa (tâm 0,3 m, cạnh 0,2 m) nên được tính là giữ nguyên.

Một lỗi `checks.py` bắt được: `p3` (Car, pp_score 0,90) bị cờ E2 (`R_DAY`, đáy box lệch mặt đất > 0,3 m); bản v1 đúng là đã hạ đáy 0,26 m và tăng h từ 1,62 lên 1,87 m · Một lỗi nó bỏ sót: `p16` (Cyclist, 0,52) quay ngược hướng, yaw lệch 173° so với v1, nhưng không có cờ nào: luật lật hướng `R_REVERSE` chỉ xét Car/Truck/Bus và cần ít nhất 2 xe cùng làn chạy ngược. Script cũng không thể thấy 4 vật bị bỏ sót vì nó chỉ kiểm các box đã có. (Chạy `ket-qua/checks.py` của nhóm ở Day 24: 35 cờ trên 28 box, trong đó 20 cờ E8 chỉ vì pre-label luôn để `occluded = 0`; ghi ở `local/t1_checks_flags_nhom.csv`.)

## 3 box tôi tin

| Frame | box_id | Class | pp_score | Vì sao tin |
|---|---|---|---|---|
| s02f10 | p1 | Car | 0,95 | Cách 11 m, 718 điểm LiDAR; v1 giữ nguyên (IoU 1,00); chỉ có cờ E8 về `occluded`, không cờ hình học |
| s02f10 | p8 | Car | 0,86 | Cách 11 m, 1 055 điểm; v1 giữ nguyên (IoU 1,00); `checks.py` không gắn cờ nào |
| s02f10 | p2 | Car | 0,93 | Cách 34 m, chỉ 94 điểm mà v1 vẫn giữ nguyên (IoU 1,00): Car score cao vẫn đúng khi ở xa |

## 3 box tôi không tin

| Frame | box_id | Class | pp_score | Vì sao không tin |
|---|---|---|---|---|
| s02f10 | p18 | Car | 0,45 | Tâm (−0,3; 0,0) trùng gốc LiDAR: đây là chính xe ego, không phải vật cần gán nhãn; v1 xóa; có cờ E2 + E7 |
| s02f10 | p16 | Cyclist | 0,52 | Hướng ngược: yaw lệch 173° so với v1; `checks.py` không bắt được |
| s02f10 | p26 | Car | 0,35 | Model tự gắn cảnh báo `warn = l` (chiều dài bất thường), `checks.py` gắn E1 + E2 + E3; v1 xóa |

Tôi tin model ở **Car có pp_score ≥ 0,8 trong phạm vi 50 m** vì 10/10 box pp_id 0–9 khớp v1 (IoU ≥ 0,84; 8 box giữ nguyên, 2 box chỉ chỉnh h hoặc w ≤ 0,27 m). Ngược lại, 10/12 box có score < 0,5 bị v1 xóa, vùng 0,5–0,8 có 2/6 box lật hướng khoảng 175° (`p11`, `p16`), và model bỏ sót cả 2 Bus trong frame.
