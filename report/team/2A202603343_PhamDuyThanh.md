# Báo cáo cá nhân · Phạm Duy Thanh

- MSSV: 2A202603343
- Mã vai: P2
- Nhóm: N001 · Lớp L5B
- Phần việc: vòng 1 đọc báo cáo script lo3, lo4; vòng 2 mở box và sửa lo1, lo2; vòng 3 xác minh lo6

## Phần việc đã làm

| Chặng | Việc | Bằng chứng |
| --- | --- | --- |
| T1 | Đo mốc trên frame s02f10: so pre-label với bản tôi sửa và với Day 24 v1 | `ket-qua/prelabel_report.md` |
| T3 | Viết 4 luật cấp lô: `batch_rule_size`, `batch_rule_center` (tách phần điểm LiDAR dồn về phía cảm biến), `batch_rule_yaw`, `batch_rule_ecodes`; cập nhật ghi chú script | `src/batch_checks.py`, `ket-qua/script_note.md`, `batch_report.json` |
| T4 vòng 1 | Đọc báo cáo script của lo3, lo4 | lo3 `L-YAW` 7/17; lo4 `L-SIZE` Car 0 % trong Bảng 4.3 |
| T4 vòng 2 | Mở 3 box lo1 và 3 box lo2, sửa cả lô bằng `fix_lot.py`, viết bàn giao cho P3 | `lo1_fixed.json`, `lo2_fixed.json`, 6 dòng trong `audit_log.csv`, 3 dòng lo1/lo2 trong `fix_log.csv` |
| T4 vòng 3 | Mở 28 box lo6 trong CVAT: 13 box ma, 12 box sai hướng, 3 box sai class | 28 dòng lo6 trong `audit_log.csv` |
| T6 | Chấm QC 22 box: 13 box lo1, 9 box lo2 | `qc.csv` (reviewer `P2`) |

## Phiếu cá nhân

| Phần | Kết luận của tôi | Dấu hiệu tôi nhìn thấy | Cần xem thêm gì, làm gì tiếp |
| --- | --- | --- | --- |
| T1 · Frame đo mốc đối chiếu (s02f10) | Pre-label tiết kiệm 55.7 % công so với vẽ mới, nhưng chỉ nên tin Car có score cao | Từ pre-label đến Day 24 v1: giữ 13, sửa 4, xoá 11, thêm 4, tức công 9.3 so với 21 nếu vẽ mới. 10/10 Car `pp_id` 0–9 (score ≥ 0.8) khớp v1 với IoU ≥ 0.84; 10/12 box score < 0.5 bị v1 xoá; `p16` Cyclist quay ngược 173° mà `checks.py` không gắn cờ; model bỏ sót 2 Bus, 1 Pedestrian, 1 Cyclist | Tôi chỉ soi 10/28 box nên con số 98.2 % trên bản tôi sửa là lạc quan. Cần soi nốt các box score 0.5–0.8 và nhìn quanh box để tìm vật bị bỏ sót. Ngưỡng 0.8 không phải bảo đảm: ở lo6 tôi ghi `s01f43:p9` (Car, score 0.92) là box ma |
| Lô của tôi ở vòng 1 (lo3, lo4) | lo3: tin `L-YAW`, còn `L-Z` là cảnh báo nhầm. lo4: `L-SIZE` của Car ở cả 3 chiều, sửa được bằng một phép co giãn cả lô | lo3: 7/17 = 0.41 Cyclist quay ngược Car gần nhất (các lô khác 0.23); `L-Z` chỉ đến từ 7 Pedestrian (−1.73 so với −1.46), còn Car −1.72 và Cyclist −1.55 khớp tham chiếu. lo4: Car 3.54 × 1.49 × 1.27 so với chuẩn 4.42 × 1.80 × 1.55, 0 % trong Bảng 4.3 (các lô khác 57 %), tỉ lệ E3 của Car 0.36 (các lô khác ≤ 0.02) | lo3: xem camera ít nhất 2 Cyclist trước khi quay. lo4: thử `--class Car --scale-l 1.25 --scale-w 1.21 --scale-h 1.22` rồi mở 2 box. Thực tế P3 sửa tay cả hai lô và xoá 96 box ở lo3, 92 box ở lo4 (xem mục cuối) |
| Lô của tôi ở vòng 2 (lo1, lo2) | lo1 lệch tâm cả lô (`L-XY`) và Cyclist nổi trên mặt đất (`L-Z`). lo2 có Cyclist bị co chiều cao (`L-SIZE`). Đã sửa cả hai lô | lo1: tâm box lệch khỏi tâm điểm, Car (+0.26; −0.28) m, Cyclist (+0.14; −0.33) m, các lô sạch ≤ 0.15 m; 3/3 box mở xác nhận. Sau `--dx -0.2 --dy 0.28` (220 box) và Cyclist `--dz -0.28` (69 box): độ lệch 0.35 → 0.08 m, đáy Cyclist so với mặt đất +0.31 → +0.03 m. lo2: Cyclist h 1.48 so với 1.75, 53 % trong bảng (các lô khác 97 %); 3/3 box mở, camera thấy người và xe cao hơn box. Sau `--scale-h 1.19` cho 31/34 box có h < 1.70: h 1.76, 67 % trong bảng, đáy −1.58 (tham chiếu −1.56) | lo1 còn cờ `L-Z` do 9 Pedestrian, nhưng đáy chỉ cao hơn mặt đất +0.13 m (các lô khác 0.00–0.17), nên tôi chưa sửa. `diagnosis.json` (đã khoá) ghi lo1 `dz -0.12`, lo2 scope `Car` và `fix` rỗng, không khớp với phép sửa thật; cần đính chính trong báo cáo nhóm |
| Lô của tôi ở vòng 3 (lo6) | `dz -0.45` sửa xong `L-Z`, nhưng lô chưa đủ sạch để Release | Đáy Car −1.23 → −1.68 (so với mặt đất +0.52 → +0.07), nhưng `L-YAW` vẫn 10/27 = 0.37 sau sửa. Trong 28 box tôi mở: riêng s01f43 có 13/36 box ma (E6; 12/13 có score < 0.5; `p25` là Car cách gốc LiDAR 1.4 m, tức chính xe thu dữ liệu), 12 box E1 lệch yaw > 90°, 3 box E4 | 28 chỗ sửa này **không có** trong `ket-qua/lo6_fixed.json`: tệp vẫn đủ 192 box và chỉ khác pre-label đúng `dz -0.45`, yaw không đổi. QC lo6 chấm trên bản đó vẫn ra 3 E6 nặng / 12 box. Cần xuất job CVAT ra `local/`, chạy lại `batch_checks.py` để xem `L-YAW`, rồi nhóm quyết có ghi `verdict_revised.json` hay không |
| Một cảnh báo của script mà tôi cho là nhầm | lo2 vẫn bị `L-SIZE` sau khi sửa | Cyclist đã hết lệch (h 1.76). Cờ còn lại chỉ do Truck w 1.93 so với 2.39, mà mốc 2.39 lấy từ đúng 6 Truck của `lo3_fixed.json` (4 box P3 thêm tay, 2 box đổi class), và do Pedestrian l 0.72 so với 0.92 trong khi 100 % box vẫn nằm trong Bảng 4.3 | Script chỉ nên so khi mốc lấy từ ≥ 2 lô và ≥ 5 box, và bỏ cờ kích thước khi 100 % box nằm trong bảng. Cờ này không nhầm hoàn toàn: QC thấy `s04f12:p17` gán Truck nhưng có cỡ xe con (4.35 × 1.89 × 1.68), đó là lỗi lẻ E4, không phải `L-SIZE` |
| Một box tôi định giữ nguyên nhưng xem kỹ lại phải sửa | lo1 `s03f49:p10` Car (`pp_id` 291) | Ở vòng 2 tôi giữ đủ 220 box lo1, chỉ dịch cả lô. Lúc QC thấy box cách 18.4 m mà chỉ có 1 điểm LiDAR trong box và 1 điểm mặt đất trong vòng 1.5 m quanh box; l 3.57, w 1.53 ngoài Bảng 4.3 → E6 nặng (box ma) | Xem camera để loại trường hợp xe bị che hoàn toàn, rồi xoá box. Chưa xoá vì sửa lúc này làm đổi `lot_sha256` và phải rút lại mẫu QC; đưa box vào phiếu lỗi box ma của model |

Một điều tôi đổi hoặc vẫn còn phân vân sau khi tự đối chiếu:

- **Tôi đổi ý về lo6.** Lúc đầu tôi nghĩ lo6 chỉ bị `L-Z`, hạ `dz` là đủ để Release. Mở box thì thấy khác: 13/36 box ở s01f43 là box ma, và 12 box quay sai hơn 90°, khớp với cờ `L-YAW` 0.37 vẫn còn sau sửa. Các chỗ sửa đó nằm trong CVAT nhưng không vào tệp nộp. Tôi cũng đã dùng 28 lượt mở box cho lo6, trong khi kế hoạch chỉ chia 6. Theo bảng quyết định, lô còn lỗi cả lô phải Rework, nên tôi nghĩ lo6 nên là **Rework** (nguyên nhân gốc `model`), hoặc ít nhất là Hold, chứ không phải Release.
- **Tôi còn phân vân về lo4.** Ở vòng 1 tôi đề xuất co giãn cả lô Car. Khi tự đối chiếu, tôi tính lại trên pre-label (135 Car trong 50 m): nhân l, w, h với 1.25, 1.21, 1.22 thì **83.7 %** box nằm trong Bảng 4.3, trong khi bản sửa tay cuối chỉ có 16.7 % (72 Car). Như vậy lo4 có thể đã tránh được Rework. Nhưng 83.7 % cao hơn hẳn mức 57 % của các lô khác: hệ số này đưa lo4 về kích thước chuẩn chứ không về mức chung của model (Car dài khoảng 4.0 m ở mọi lô). Chưa mở box thì chưa biết mức nào đúng với vật thật.

## Exit ticket

**1. Lỗi cả lô của lô khác lỗi một box thế nào? Nêu một mã `L-*` và một số đo đủ để người khác xác minh.**

Lỗi một box là một hình hộp sai riêng, các box quanh nó vẫn đúng, nên sửa tay box đó. Lỗi cả lô là cùng một sai lệch, cùng chiều và cùng độ lớn, lặp lại trên gần hết box của một hoặc nhiều class. Vì vậy phải đo bằng trung vị của cả lô, so với các lô khác, và sửa bằng một tham số cho cả lô. Ví dụ `L-XY` của lo1: sau khi tách phần điểm LiDAR dồn về phía cảm biến, tâm box Car lệch khỏi tâm điểm (+0.263; −0.283) m (62 box), trong khi trung vị các lô khác là (+0.055; −0.006), tức lệch 0.346 m, vượt ngưỡng 0.3 m. Cyclist lệch cùng hướng: (+0.141; −0.330) so với (−0.033; −0.053), tức 0.327 m. Hai class cùng lệch về +x, −y, nên tôi sửa cả lô bằng `--dx -0.2 --dy 0.28`. Ngược lại, ở `lo1 s01f29:p10` (Car, trong mẫu QC), đám điểm nằm hẳn về một phía và box lệch khoảng 1 m, trong khi phần lệch còn lại của cả lô sau sửa chỉ 0.08 m. Đó là lỗi một box (E7), phải sửa riêng. Người khác xác minh bằng `python src/batch_checks.py data --out <tệp>`, rồi đọc `shift_x_car`, `shift_y_car`, `off_m_car` trong mục `L-XY` của lo1.

**2. Sau một phép sửa, bằng chứng nào cho bạn giữ hay hoàn tác? Nêu một chỉ số trước và sau sửa, và cách xác minh trên box khác.**

Tôi giữ phép sửa khi chỉ số tiến về mức của các lô sạch mà không vượt sang phía bên kia, không làm class khác xấu đi, và các box không dùng để ước lượng tham số cũng khớp. Nếu không đạt thì hoàn tác: đưa tệp sửa ra `local/`. Ví dụ phép `--class Cyclist --dz -0.28` ở lo1: đáy Cyclist so với mặt đất **trước +0.31 m, sau +0.03 m** (lo3 +0.06, lo5 +0.03), đáy trung vị −1.18 → −1.46. Tôi không dùng `-0.38`, dù đó là số đưa đáy về đúng tham chiếu −1.56, vì mặt đất ở lo1 cao hơn tham chiếu khoảng 0.1 m (Car −1.63 so với −1.74): hạ 0.38 m sẽ kéo Cyclist xuống dưới đất 0.07 m, tức chỉ số xấu đi theo chiều ngược lại. Xác minh trên box khác 3 box đã mở: `s05f39:p24` (Cyclist) trước sửa nổi +0.42 m và lệch 0.8 m về −y, sau sửa đáy còn +0.14 m và đỉnh box khớp đỉnh điểm ở 1.85 m; `s01f59:p39` (Cyclist) có đáy +0.15 m, đỉnh điểm 1.92 m so với đỉnh box 1.95 m. Mở box khác cũng cho thấy giới hạn của phép sửa cả lô: ở lo2, sau khi giãn chiều cao, `s01f44:p6` vẫn chỉ cao 1.10 m, nên box đó được ghi là lỗi lẻ chứ không phải lý do để giãn thêm cả lô.

**3. Nếu lô sau sửa chỉ còn 7 box đủ điều kiện QC, nhóm chọn quyết định gì và ghi ở đâu?**

Chọn **Hold** và giữ Hold đến lúc nộp. Nhóm chấm hết 7 box đó trong `qc.csv` (lệnh rút mẫu tự bù box từ lô khác cho đủ 60), ghi `"qc_shortfall": "Còn 7 box trong bán kính 50 m sau sửa"` vào mục của lô đó trong `ket-qua/diagnosis.json`, kèm `root_cause` là một trong `nhãn`, `model`, `cảm biến`, `quy trình`. Seed rút mẫu và số box thực tế ghi vào `ket-qua/decision.md`. Nhóm tôi đã gần gặp trường hợp này: sau khi sửa tay, lo3 chỉ còn 99 box (từ 183) và lo4 còn 91 box (từ 170), nhưng mỗi lô vẫn rút đủ 8 box QC.
