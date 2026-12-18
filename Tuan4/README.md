# Tuần 4 · Độ trễ chuyến bay với Apache Pig

[← Tuần 3](../Tuan3/) · [Trang chính](../README.md) · [Tuần 5 →](../Tuan5/) · [Báo cáo](2001230161_NguyenTienDat_Tuan3_Tuan4.docx)

Chạy từ `Tuan4` sau khi cài [thư viện Python](../requirements.txt). Dữ liệu là mười năm 1987–1996 của Data Expo 2009. Các bảng trong [doi_chieu](doi_chieu/) được tính bằng pandas. Bản lưu hiện tại chưa có đầu ra Pig trên YARN.

## Xem nhanh hoặc tính lại bằng Python

Để vẽ lại từ các bảng nhỏ đi kèm, chỉ cần hai lệnh sau.

```powershell
python bieu_do.py doi_chieu
python bao_cao.py doi_chieu
```

Để tính lại từ CSV khi không dùng Docker, cài curl và chạy từ `Tuan4`. Nếu đã chạy bài 2 của tuần 3 thì có thể bỏ dòng tải.

```powershell
python ../Tuan3/download.py --dest ../Tuan3/dataexpo
python doi_chieu.py
python bieu_do.py doi_chieu
python bao_cao.py doi_chieu
```

## Chạy Pig trên cụm

Hoàn thành [bài 1 và 2 tuần 3](../Tuan3/README.md). Kiểm tra HDFS có 10 CSV và YARN có hai nút RUNNING. Docker cần truy cập Internet để tải Pig 0.18.0. Nếu mạng chậm, có thể đặt sẵn bản phân phối Hadoop 3 `pig-0.18.0.tar.gz` trong thư mục này.

```powershell
docker compose -f ../Tuan3/compose.yaml exec -T hadoop-master hdfs dfs -ls /dataexpo/input
powershell -ExecutionPolicy Bypass -File .\Tuan4.ps1
```

[Tuan4.ps1](Tuan4.ps1) sao chép [mã Pig](tuan4.pig), [cấu hình MapReduce](mapred-site.xml) và [script cài đặt](pig.sh) vào Master. Script lưu nhật ký tại `pig.log` và tải kết quả về `pig_results/<thời điểm>/`. Báo cáo chỉ được tạo sau khi so sánh với các bảng đối chiếu nếu chúng có mặt.

| Bài | Thư mục trong `/dataexpo` | Chỉ tiêu |
|---|---|---|
| 4 | `out_month_delay` | Tổng phút trễ dương theo tháng |
| 5 | `out_top5_carrier` | Năm hãng có thời gian trễ đến trung bình thấp nhất |
| 6 | `out_top10_origin` | Mười sân bay có tổng phút trễ đi lớn nhất |
| 7 | `out_month_rate` | Tỷ lệ chuyến trễ trong các chuyến không bị hủy |
| 8 | Máy cá nhân | [Biểu đồ tháng](doi_chieu/thang.png) và [sân bay](doi_chieu/san_bay.png) |

Nếu cả bốn đầu ra đã có trên HDFS, chạy `powershell -ExecutionPolicy Bypass -File .\Tuan4.ps1 -Collect` để lấy lại. Khi thiếu một phần, hãy kiểm tra nhật ký và lưu các thư mục đã có sang vị trí khác trước khi chạy lại. Pig sẽ dừng nếu đường dẫn đích đã tồn tại.
