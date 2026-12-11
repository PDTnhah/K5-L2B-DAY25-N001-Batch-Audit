# Báo cáo nhóm · Day 25

- **Mã nhóm:** N001 · **Level:** K5
- **Phân công:** xem [TEAM.md](../../TEAM.md) (4 người, vai P1 Thái · P2 Thanh · P3 Giang · P4 Đức)
- **Dẫn chứng:** [thư mục bài nộp](../../ket-qua/)

## Tóm tắt

Cả 6 lô đều có lỗi của model sinh pre-label, nặng nhất là **đáy box lơ lửng**: 400 trên 516 cờ là `E2`, và ở mọi lô đáy box trung vị cao hơn mặt đất tham chiếu. Nhóm mở **40 lượt** box (đúng ngân sách), ghi 25 phép sửa trong `fix_log.csv`, chấm **60 box QC** và kết luận **5 lô Release, 1 lô Rework** (lo4).

## Bảng 6 lô

| Lô | Chẩn đoán ban đầu | Phép sửa giữ lại | Kết quả QC (n=box) | Quyết định |
| --- | --- | --- | --- | --- |
| lo1 | L-XY → L-Z; đáy box cao hơn mặt đất (Car −1.62 so với −1.74) | dx/dy −0.2/0.28 cả lô; dz −0.28 Cyclist | 13 box: 1 nặng, 2 chính; E3 3, E6 2, E7 1 | Release |
| lo2 | L-SIZE; chỉ 50,8 % Car trong Bảng 4.3 | 1 phép sửa | 9 box: 0 nặng, 4 chính; E3 3, E4 1, E7 1 | Release |
| lo3 | L-YAW → L-SIZE; Cyclist quay ngược | yaw 21 box; xoá 96 box thừa | 8 box: 1 nặng; E6 1 | Release |
| lo4 | L-SIZE; chỉ 16,7 % Car trong Bảng 4.3 (tham chiếu 57,7 %) | 10 phép sửa (xoá box, sửa yaw) | 8 box: 0 nặng, 3 chính; E3 5, E8 2 | **Rework** |
| lo5 | L-SIZE; Car 69,1 % trong bảng; 3 cờ E6 Pedestrian | 2 phép sửa | 10 box: 1 nặng, 1 chính; E6 4, E2 1, E3 1, E4 1 | Release |
| lo6 | L-YAW; Cyclist quay ngược 10/27; đáy box +0.51 m | dz −0.55 Car | 12 box: 3 nặng, 1 chính; E6 3, E3 1, E4 1 | Release |

## Quy trình

- **Vòng 1** đọc báo cáo script cho lo1–lo6, ghi chỗ bỏ sót và cảnh báo nhầm trong `script_note.md`.
- **Vòng 2** mỗi người mở box và sửa lô mình phụ trách, xuất `lo<n>_fixed.json`, ghi `audit_log.csv` (40 lượt) và `fix_log.csv` (25 dòng).
- **Vòng 3** xác minh sau sửa bằng cách tính lại đáy box theo class trên tệp cuối.
- **T6** rút 60 box QC bằng seed `random.seed("N001")` từ bản cuối, rồi chấm theo mã `E1`–`E8`.

## Kết quả chính

**Trước và sau sửa, đáy box Car (trung vị, tham chiếu −1.74 m):**

| Lô | Trước | Sau |
| --- | ---: | ---: |
| lo1 | −1.62 | −1.62 |
| lo4 | chưa đo riêng | — |
| lo6 | −1.23 | −1.68 |

Số cờ trên cả 6 lô: **516 → 379**.

**QC 60 box theo mã:**

| Mã | Số box | Nghĩa |
| --- | ---: | --- |
| OK | 29 | box đúng |
| E3 | 13 | sai kích thước |
| E6 | 10 | box ma / quá ít điểm |
| E4 | 3 | sai class |
| E7 | 2 | tâm lệch |
| E8 | 2 | sai occluded |
| E2 | 1 | đáy lệch mặt đất |

`E3` chiếm nhiều nhất trong các box lỗi, tập trung ở lo4 (5/8) và lo1, lo2 (mỗi lô 3) — khớp với cờ `L-SIZE` của script.

## Kết luận sau phản biện và điều nhóm bỏ sót

- **Giữ nguyên 5 Release và Rework cho lo4.** lo4 có 3/8 box sai kích thước cả ba chiều, không chỉnh tay được.
- **Điều bỏ sót 1:** `E6` ở box xa chưa được phân biệt giữa box ma thật và vật bị che thưa điểm. Có 10 box `E6` trong QC, nếu phần lớn là vật thật bị che thì tỉ lệ lỗi thực tế thấp hơn con số trên.
- **Điều bỏ sót 2:** lo2 `s04f12 p17` đã đổi Truck → Car trong CVAT nhưng `lo2_fixed.json` vẫn ghi Truck. Sửa lúc này sẽ đổi `lot_sha256` và phải rút mẫu QC lại, nên nhóm giữ nguyên và ghi nhận `E4`.
- **Điều bỏ sót 3:** khoảng cách ≥ 50 m không có box nào bị gắn cờ, nhưng nhóm cũng chưa soi vùng đó.
