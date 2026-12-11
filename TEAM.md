# TEAM · Day 25

- Mã nhóm: N001
- Lớp: K5

Mỗi người có một mã vai `P1` … `P5`; dùng đúng mã này trong mọi nhật ký. T4 có 3 vòng, sau mỗi vòng lô chuyển sang người kế tiếp, nên mỗi lô qua 3 người. `lo1` … `lo6` trong bảng là 6 lô; số lô trong ô là lô bạn phụ trách ở vòng đó.

## Thành viên

Mỗi người một dòng. Giữ nguyên cột MSSV vì `labkit` đối chiếu cột này với tên tệp báo cáo cá nhân.

| MSSV | Họ và tên | Mã vai | Phần việc |
| --- | --- | --- | --- |
| 202604065 | Trần Trọng Thái | P1 | Vòng 1 đọc báo cáo script lo1, lo2; vòng 2 mở box và sửa lo6; vòng 3 xác minh lo5 |
| 202603343 | Phạm Duy Thanh | P2 | Vòng 1 đọc báo cáo script lo3, lo4; vòng 2 mở box và sửa lo1, lo2; vòng 3 xác minh lo6 |
| 202603233 | Nguyễn Thị Hương Giang | P3 | Vòng 1 đọc báo cáo script lo5; vòng 2 mở box và sửa lo3, lo4; vòng 3 xác minh lo1, lo2 |
| 202603326 | Nguyễn Ngọc Đức | P4 | Vòng 1 đọc báo cáo script lo6; vòng 2 mở box và sửa lo5; vòng 3 xác minh lo3, lo4 |

## Chia vòng

Nhóm có **4 người**, dùng bảng dưới đây.

| Vòng | P1 | P2 | P3 | P4 |
| --- | --- | --- | --- | --- |
| 1 · Đọc báo cáo script | lo1, lo2 | lo3, lo4 | lo5 | lo6 |
| 2 · Mở box và sửa | lo6 | lo1, lo2 | lo3, lo4 | lo5 |
| 3 · Xác minh sau sửa | lo5 | lo6 | lo1, lo2 | lo3, lo4 |

Mã vai: `P1` Thái · `P2` Thanh · `P3` Giang · `P4` Đức.

| Vai trò | Thành viên |
| --- | --- |
| Phụ trách hướng dẫn: kế hoạch, mã lỗi, luật quyết định, nguyên nhân gốc | |
| Phụ trách script: `batch_checks.py`, `fix_lot.py` | |
| Phụ trách nhật ký: nhật ký mở box và sửa, ngân sách, báo cáo lỗi model, phiếu lỗi | |
| Phụ trách QC: QC ≥ 60 box, `qc.csv`, `decision.md` | |

Làm lô nào thì ngồi máy giữ task của lô đó; máy chung giữ đủ 6 lô (xem [RULES](RULES.md)). Mỗi người ghi một quyết định mình đã đổi sau khi mở box, đưa vào slide 4.
