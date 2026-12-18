# Hướng dẫn hoàn thiện BTVN Tuần 1

## 1. Việc bắt buộc phải tự làm (theo nguyên tắc sử dụng AI của đề)
Đề chỉ chấm khi: **(1)** tham số theo MSSV của chính bạn, **(2)** phần giải thích viết bằng lời của bạn và đối chiếu đúng số thực tế chạy ra. Vì vậy:

1. Mở notebook `BTVN1_HoTen_MSSV.ipynb` trên Google Colab.
2. Ở ô tham số, sửa `MSSV = "0000000000"` thành MSSV thật. Code tự tính:
   - `K = int(MSSV[-2:]) % 24` (khung giờ)
   - `D = int(MSSV[-1]) + 2` (ngưỡng dặm)
3. Runtime → Run all. Chờ mọi ô chạy xong.
4. Xem số liệu thật, rồi **viết lại 4 ô Markdown "NHẬN XÉT"** (thay các dấu `…` bằng số của bạn, diễn đạt theo cách của bạn).
5. Đổi tên file thành `BTVN1_HoTen_MSSV.ipynb`, tải bằng File → Download → Download .ipynb. File phải **giữ nguyên Output**.

## 2. Giải thích từng nhiệm vụ

### Nhiệm vụ 1 (3.5 điểm)
- Lấy giờ bằng `hour(tpep_pickup_datetime)`, lọc `giờ == K`, `trip_distance > D`, `total_amount > 0`.
- `groupBy("payment_type")` rồi `count(*)` (tổng chuyến) và `avg(tip_amount)` (boa trung bình).
- Nhớ **ghi rõ K và D** (ô code đã in sẵn, và có chỗ điền trong phần nhận xét).
- Điều kiện lọc có thể làm số dòng ít (nhất là khi D lớn, ví dụ 9–11 dặm); nhóm nào ít chuyến thì trung bình kém tin cậy, hãy nói rõ.

### Nhiệm vụ 2 (3.5 điểm)
**(a) Các vấn đề của code gốc** (cần ít nhất 2; notebook có số liệu chứng minh):
| Vấn đề | Cách chứng minh trong notebook |
|---|---|
| Giá trị `None` (key `None`, hoặc `None + số` gây `TypeError`) | Đếm số dòng None; chạy ví dụ giả lập gây lỗi |
| Dữ liệu âm / bằng 0 / 0 khách làm sai doanh thu | Đếm `total_amount < 0`, `= 0`, `passenger_count = 0` |
| Key là số thực (`1.0`) | Xem danh sách key của code gốc |
| `.rdd` nạp mọi cột và đi qua lambda Python | So sánh thời gian ở bước (b) |

**(b) Viết lại bằng DataFrame:** `select` 2 cột → `filter` bỏ None/âm/0 → `cast("int")` → `groupBy` → `agg(sum)`.
Nhanh hơn vì: chỉ đọc 2 cột Parquet (column pruning), chạy trong JVM với Catalyst/Tungsten, không đẩy từng dòng qua Python.

> Lưu ý: file tháng 01/2024 có thể **không có `None` ở `total_amount`**, nhưng thường có `None` ở `passenger_count`. Notebook đã tính sẵn nên bạn cứ ghi đúng con số nó in ra. Nếu số đo thời gian của bạn không khác nhiều, vẫn ghi trung thực rồi giải thích.

### Nhiệm vụ 3 (3.0 điểm)
- **Ô 1:** đọc file + `filter`, `withColumn`, `groupBy` và **không** gọi `show/count/collect`. Đo bằng `time.time()`, thường ra vài chục mili-giây hoặc ít hơn.
- **Ô 2:** gọi `.show()`, mất vài giây.
- **Giải thích:** `filter/withColumn/groupBy` là *transformation*, Spark chỉ ghi lại kế hoạch (DAG), chưa xử lý dữ liệu. `.show()` là *action* nên mới kích hoạt đọc và tính toán. Việc Ô 1 làm thật chỉ là đọc metadata/schema của Parquet.
- Ô `explain()` (tùy chọn) cho thấy kế hoạch Spark đã chuẩn bị, giúp bài giải thích thuyết phục hơn.

## 3. Lỗi thường gặp
| Hiện tượng | Cách xử lý |
|---|---|
| `ValueError` ở dòng `K = int(MSSV[-2:])` | MSSV phải là chuỗi toàn chữ số, đặt trong dấu nháy |
| `NameError: df is not defined` | Chạy lại các ô từ đầu (Colab bị reset) |
| Chạy chậm | Bình thường với ~3 triệu dòng; Ô so sánh thời gian chạy mỗi cách 3 lần nên mất vài phút |
| Ô 1 ở Nhiệm vụ 3 không còn nhanh | Đã gọi action trong ô đó; chỉ giữ khai báo biến đổi |

## 4. Danh sách kiểm tra trước khi nộp
- [ ] Đã thay `MSSV` thật; K và D hiển thị đúng.
- [ ] Mọi ô đã chạy, có Output, không lỗi đỏ.
- [ ] 4 ô "NHẬN XÉT" đã viết lại bằng lời của bạn, **không còn dấu `…`**, số khớp output.
- [ ] Tên file `BTVN1_HoTen_MSSV.ipynb`, tải từ Colab (giữ Output).
