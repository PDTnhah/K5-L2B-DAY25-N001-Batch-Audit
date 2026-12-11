# Báo cáo cá nhân · Day 25

- **MSSV:** 2A202603326
- **Họ và tên:** Nguyễn Ngọc Đức
- **Mã vai:** P4 (nhóm 4 người)
- **Lô phụ trách ở T4:** vòng 1 đọc báo cáo script **lo6** · vòng 2 mở box và sửa **lo5** · vòng 3 xác minh sau sửa **lo3, lo4**

## 1. Phần việc của tôi

- **Đo cả 6 lô bằng script (không tốn lượt soi):** viết `local/lot_stats.py` (trung vị l/w/h, đáy box, tỉ lệ trong Bảng 4.3), `local/yaw_stats.py` (tỉ lệ Cyclist quay ngược Car gần nhất trong 8 m) và `local/xy_stats.py` (lệch tâm box so với tâm điểm LiDAR, đáy box so với `ctx.ground_z`), dùng lại `LotContext` của `src/batch_checks.py`.
- **Vòng 1 · lo6:** chẩn đoán **L-Z** và sửa cả lô bằng `--dz -0.45` cho 192 box. Đáy − mặt đất (trung vị) của Car từ +0,52 xuống **+0,07 m**, Cyclist từ +0,55 xuống **+0,10 m**; số Car bị cờ E2 từ 91/117 xuống 35/117 (đo lại trên `lo6_fixed.json` cuối). Tôi không mở box lo6 nào; P2 mở 28 box ở vòng 2 (`audit_log.csv`).
- **Vòng 2 · lo5:** mở 6 box (5 Pedestrian, 1 Car đối chứng). Kết quả: 3 box ma E6 (`s01f40:p29`, `s02f33:p18`, `s01f18:p21`), 2 box chưa đủ bằng chứng, Car đối chứng OK. Kết luận **không có lỗi cả lô**, chỉ xóa 3 box ma (182 → 179 box). Car (123 box) và Cyclist (49 box) giữ nguyên.
- **Vòng 3 · lo3, lo4:** mới so bản sửa tay với bản gốc bằng script, **chưa mở box nào để xác minh**. lo3: 13/17 Cyclist được giữ lại phải quay ngược. lo4: Car trong Bảng 4.3 mới từ 0% lên 17% (các lô khác khoảng 57%), nên L-SIZE chưa hết. Nhóm chốt lo4 **Rework** (TK-01).
- **QC lo5 (T6):** chấm 10 box rút bằng seed `N001`. Kết quả: 3 OK, 1 `nang` (`s04f13:p22` E3: L 3,72 m, W 1,67 m), 1 `chinh` (`s01f18:p10` E6: 1 điểm LiDAR), 5 `nhe`. Tỉ lệ lỗi chính 2/10 = 0,2 → **Release**. Trong đó 2 box E6 (`s02f33:p17`, `s04f58:p11`) có tâm cách gốc LiDAR 0,4 và 1,1 m, tức trùng xe thu dữ liệu.
- **Nhật ký:** 6 dòng lo5 trong `audit_log.csv`; các dòng lo5 và lo6 trong `fix_log.csv`.

## 2. Phiếu cá nhân

| Phần | Kết luận của tôi | Dấu hiệu tôi nhìn thấy | Cần xem thêm gì, làm gì tiếp |
|---|---|---|---|
| T1 · Frame đo mốc đối chiếu (s02f10, theo `prelabel_report.md` của nhóm) | Pre-label tiết kiệm công: 9,3 so với 21 nếu vẽ mới, tức 55,7% | So với bản Day 24 v1: giữ 13, sửa 4, xóa 11, thêm 4 box; 10/12 box score < 0,5 bị v1 xóa | Không tin score thấp; model bỏ sót 2 Bus, 1 Pedestrian, 1 Cyclist nên phải nhìn quanh box, script không thấy được |
| Lô của tôi ở vòng 1 (lo6) | L-Z: mọi box bay cao, chiều cao box không đổi | Đáy − mặt đất: Car +0,52 m (n=117), Cyclist +0,56 m (n=56); lo1–lo5: Car +0,05…+0,14 m, Cyclist +0,03…+0,21 m | Đã sửa `--dz -0.45`: Car +0,07 m, Cyclist +0,11 m; còn phải mở ≥ 2 box để xác minh. Cyclist ngược hướng 37% (10/27) vẫn còn cờ L-YAW, cần xem camera |
| Lô của tôi ở vòng 2 (lo5) | Không có lỗi cả lô → đề xuất Release với `lo5_fixed.json` (xóa 3 box ma) | Car/Cyclist sạch; 3/5 Pedestrian mở ra là cột/thân cây (E6) | Ghi phiếu lỗi cho đội model về Pedestrian ma; 2 Pedestrian còn chưa đủ bằng chứng (`s02f33:p4`, `s05f19:p7`) nên giữ lại |
| Lô của tôi ở vòng 3 (lo3, lo4) | lo3: L-YAW, đã quay lại; lo4: L-SIZE, sửa tay chưa hết | lo3: 13/17 Cyclist được giữ lại phải quay ngược; lo4: Car trong Bảng 4.3 chỉ 0% → 17%, các lô khác khoảng 57% | Mở ≥ 2 box mỗi lô để xác minh; lo4 thử co giãn cả lô Car từ bản gốc; hỏi lý do xóa 96 và 92 box |
| Một cảnh báo của script mà tôi cho là nhầm | lo3 bị báo L-Z | Chỉ do 7 Pedestrian lệch −0,27 m so với mốc, trong khi đáy của chúng khớp mặt đất quanh box (+0,01 m); Car +0,02, Cyclist +0,01 so với mốc | Script nên bỏ qua class có quá ít box |
| Một box tôi định giữ nguyên nhưng xem kỹ lại phải sửa | `lo5 s01f40:p29` (pp_id 634) | Số liệu chỉ gợi ý E2 (đáy cao +0,45 m); LiDAR và camera cho thấy là cột, không có người → E6 | Đã xóa trong `lo5_fixed.json`; ghi phiếu lỗi |

**Một điều tôi đổi hoặc vẫn còn phân vân sau khi tự đối chiếu:**

- **Tôi phân vân với quyết định Release cho lo6.** Sau sửa, lo6 hết L-Z nhưng vẫn còn cờ **L-YAW**: 10/27 Cyclist (0,37) quay ngược Car gần nhất, vượt ngưỡng 0,30, trong khi các lô khác ở mức 0,194 (TK-02). P2 cũng ghi 12 box E1 `nang` ở lo6 trong `audit_log.csv`. Theo bảng quyết định, "vẫn còn lỗi cả lô" là **Rework**. Nếu nhóm cho rằng 27 box là mẫu quá nhỏ thì nên chọn **Hold**, chứ không phải Release.
- **Tôi chấm hơi nhẹ các box trùng xe thu dữ liệu.** Trong QC, tôi chấm 2 box này là E6 `nhe`. Nhưng Car có tâm cách gốc LiDAR dưới 1,5 m lặp lại ở nhiều lô (lo1 còn 5 box, lo5 còn 5, lo6 còn 7; lo3 và lo4 hết sau khi sửa tay). Đây là box ma lặp của model, đáng có một phiếu lỗi riêng chứ không chỉ là lỗi lẻ.

## 3. Exit ticket

**1. Lỗi cả lô của lô khác lỗi một box thế nào? Nêu một mã L-\* và một số đo đủ để người khác xác minh.**

Lỗi cả lô là cùng một sai lệch lặp lại trên gần như mọi box của một class, và lệch rõ so với các lô khác của cùng model. Ví dụ lo6 bị **L-Z**: trung vị (đáy box − mặt đất LiDAR) của Car là **+0,52 m trên 117 box**, của Cyclist là +0,56 m trên 56 box, trong khi lo1–lo5 chỉ +0,05…+0,14 m (Car) và +0,03…+0,21 m (Cyclist). Vì lệch đều nên một phép `--dz` sửa được cả lô. Ngược lại, `lo5 s02f33:p18` cũng bay khoảng 0,9 m nhưng chỉ là một box ma (cột): các Pedestrian khác trong lô lệch mỗi box một kiểu, Car và Cyclist của lô sạch, nên đó là lỗi của một box, xóa riêng box đó và ghi phiếu lỗi chứ không sửa cả lô.

**2. Sau một phép sửa, bằng chứng nào cho bạn giữ hay hoàn tác? Nêu một chỉ số trước và sau sửa, và cách xác minh trên box khác.**

Giữ phép sửa khi chỉ số của lô quay về mức của các lô sạch mà không làm class nào khác xấu đi; hoàn tác khi chỉ số xấu đi. Với lo6, trung vị (đáy box − mặt đất) của Car trước sửa là +0,52 m, sau `--dz -0.45` là **+0,07 m** (lô sạch +0,05…+0,14 m), Cyclist từ +0,56 xuống +0,11 m, số Car bị cờ E2 giảm từ 91/128 xuống 35/128 → giữ phép sửa. Ngược lại, lo4 sau sửa tay mới có 17% Car trong Bảng 4.3 (các lô khác khoảng 57%) → chưa đạt, phải sửa tiếp. Để xác minh, mở ít nhất 2 box **khác** các box đã dùng để đo tham số, xem ở view bên trong CVAT xem đáy box có chạm điểm mặt đất không, và ghi vào `audit_log.csv`.

**3. Nếu lô sau sửa chỉ còn 7 box đủ điều kiện QC, nhóm chọn quyết định gì và ghi ở đâu?**

Chọn **Hold** và giữ Hold đến lúc nộp. Xem hết 7 box đó trong `qc.csv` (lệnh rút mẫu lấy thêm box từ lô khác cho đủ 60), ghi `"qc_shortfall": "Còn 7 box trong bán kính 50 m sau sửa"` vào mục của lô đó trong `ket-qua/diagnosis.json`, kèm `root_cause`.
