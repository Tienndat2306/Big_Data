# Tuần 3 · Vận hành HDFS, YARN và Spark Standalone

[Trang chính](../README.md) · [Tuần 2](../Tuan2/) · [Tuần 4](../Tuan4/) · [Báo cáo](2001230161_NguyenTienDat_Tuan3.docx)

Mở Docker Desktop ở chế độ Linux containers. Chạy từ thư mục `Tuan3` trong PowerShell. [run.ps1](run.ps1) tự build image dùng chung cho một Master và hai Worker. Bài 1 và 3 có thể chạy mà không cần tải dữ liệu chuyến bay.

```powershell
powershell -ExecutionPolicy Bypass -File .\run.ps1 1
powershell -ExecutionPolicy Bypass -File .\run.ps1 2
powershell -ExecutionPolicy Bypass -File .\run.ps1 3
```

Bỏ số để chạy liên tiếp. Cần mạng cho lần dựng image đầu và để tải dữ liệu còn thiếu. Nên dành khoảng 25 GB trống cho image, CSV và hai bản sao HDFS. Khi xong chạy `docker compose stop`. Dữ liệu HDFS nằm trong các volume nn, dn1, dn2. Nếu gặp lỗi khởi động, xem `docker compose logs` và `docker compose exec hadoop-master bash -c 'tail /opt/hadoop/logs/*.log'`.

## Bài 1 — Vận hành và giám sát

Compose chạy node.sh bằng hadoopuser. Mỗi container tự khởi động các daemon tương ứng thay cho việc dùng SSH giữa các máy. NameNode chỉ định dạng khi chưa có thư mục name. Master quản lý metadata HDFS, tài nguyên YARN và ứng dụng Spark Standalone. Hai Slave lưu block và thực thi tác vụ.

Chụp terminal jps của cả ba máy, đối chiếu với ketqua/bai1.txt và hai tệp hadoop-slave*.txt. Master cần NameNode, SecondaryNameNode, ResourceManager, Master. Mỗi Slave cần DataNode, NodeManager, Worker.

| Ảnh cần chụp từ Windows | Dấu hiệu cần thấy |
|---|---|
| [NameNode – Datanodes](http://localhost:9870/dfshealth.html#tab-datanode) | Hai DataNode In Service |
| [ResourceManager](http://localhost:8088/cluster) | Active Nodes bằng 2 |
| [Spark Master](http://localhost:8080/) | Hai Worker ALIVE |

## Bài 2 — Dữ liệu và block

download.py lấy 1987–1996 từ [Harvard Dataverse](https://dataverse.harvard.edu/dataset.xhtml?persistentId=doi:10.7910/DVN/HG7NV7). Có thể đặt sẵn 1987.csv đến 1996.csv hoặc các bản .csv.bz2 trong dataexpo cạnh run.ps1. Thư mục này được gắn vào ~/dataexpo trên Master. Script kiểm tra tiêu đề 29 cột và năm của dòng đầu, sau đó đưa các tệp còn thiếu vào /dataexpo/input. Tệp cùng kích thước trên HDFS được giữ lại, không so sánh toàn bộ nội dung CSV.

Chụp bảng liệt kê 10 tệp và phần fsck trong ketqua/bai2.txt. Ghi số byte từ dòng 1987.csv, số block từ Total blocks (validated). Với mỗi dòng blk_, ghi địa chỉ IP trước cổng truyền dữ liệu trong danh sách DatanodeInfoWithStorage. Đối chiếu tên máy với dfsadmin -report ở bài 1.

| Dung lượng 1987.csv (byte) | Kích thước block (byte) | Tổng số block | Trạng thái fsck |
|---|---|---|---|
| 127.162.942 | 134.217.728 | 1 | HEALTHY |

| Mã block | IP bản sao 1 | IP bản sao 2 |
|---|---|---|
| blk_1073741825_1001 | 172.18.0.4 | 172.18.0.3 |

Hai bảng ghi lại [lần chạy đã lưu](ketqua/20261218_204129/). IP và mã block có thể đổi sau khi tạo lại cụm. Số block bằng dung lượng chia cho cỡ block rồi làm tròn lên. Hai bản sao chỉ tính một lần.

## Bài 3 — WordCount

bai.sh tải wordcount_in.txt lên HDFS và gọi spark-submit với spark://hadoop-master:7077. Chương trình tách theo khoảng trắng, chuyển sang chữ thường, gán mỗi từ giá trị 1 rồi cộng theo khóa bằng reduceByKey. Mỗi Worker được cấu hình một lõi để phân bố hai lõi trên hai máy.

Khi thấy kết quả, trong 120 giây chụp terminal, [ứng dụng đang chạy trên Spark Master](http://localhost:8080/) và [Executors](http://localhost:4040/executors/). Ghi Application ID và hai địa chỉ executor, bỏ dòng driver. Chạy lại bài 3 nếu lỡ thời điểm chụp.

Tính tay từ 9 từ trong tệp mẫu cho kết quả dự kiến hadoop 2, hdfs 2, reads 1, spark 3, yarn 1. Đối chiếu với ketqua/bai3.txt trước khi nhận xét.

## Tạo báo cáo

Sau khi cài [thư viện Python](../requirements.txt), có thể tạo lại Word từ nhật ký lưu sẵn. Để chạy toàn bộ và thu ảnh mới, bỏ tham số `-From` và đường dẫn. Chế độ chụp ảnh cần Chrome hoặc Edge trên Windows.

```powershell
powershell -ExecutionPolicy Bypass -File .\BaoCao.ps1 -From .\ketqua\20261218_204129
```

Giữ các volume cho tuần 4. Nếu đã xóa volume, chạy lại bài 1 và 2 để nạp HDFS.
