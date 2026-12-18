# Hồ sơ môi trường thực hành & kiểm tra Big Data

Thư mục này chứa cấu hình Docker tái lập môi trường thực hành PySpark theo **Phiếu chuẩn bị môi trường thực hành ở nhà**.

## 1. Phiên bản phần mềm & Cấu hình phần cứng cố định

| Thành phần | Giá trị cố định |
|---|---|
| Hệ điều hành container | Linux (Debian 13 Trixie, base `python:3.11-slim`) |
| Python | `3.11.18` |
| Java (JRE) | `OpenJDK 21.0.13.1` (`default-jre-headless`) |
| Apache Spark / PySpark | `3.5.3` (chế độ cục bộ `local[2]`) |
| Thư viện Python | `pandas==2.2.3`, `matplotlib==3.9.2`, `seaborn==0.13.2`, `jupyterlab==4.2.5`, `notebook==7.2.2` |
| Giới hạn CPU container | **2.0 CPUs** (`cpus: 2.0`) |
| Giới hạn RAM container | **4 GB** (`mem_limit: 4g`, `mem_reservation: 2g`) |

> Giới hạn CPU và RAM được khai báo cố định trong `compose.yaml` và giữ nguyên trong suốt bài kiểm tra.

## 2. Đường dẫn gắn thư mục (Volumes)

| Trên máy Windows (Host) | Trong Docker Container | Mục đích |
|---|---|---|
| `./data` (`D:\Big_Data\ThucHanh\KiemTra\data`) | `/workspace/data` | Đặt các tệp CSV dữ liệu đầu vào |
| `./notebooks` (`D:\Big_Data\ThucHanh\KiemTra\notebooks`) | `/workspace/notebooks` | Lưu tệp `.ipynb` và mã nguồn làm bài |
| `./output` (`D:\Big_Data\ThucHanh\KiemTra\output`) | `/workspace/output` | Lưu tập sạch và tập cách ly dạng Parquet |
| `./results` (`D:\Big_Data\ThucHanh\KiemTra\results`) | `/workspace/results` | Lưu các bảng CSV kết quả và biểu đồ PNG |

Ví dụ đọc tệp CSV trong Spark:
```python
df = spark.read.csv("/workspace/data/ten_file.csv", header=True, inferSchema=True)
```

## 3. Lệnh khởi động và dừng container

Mở PowerShell tại thư mục `D:\Big_Data\ThucHanh\KiemTra`:

- **Build image (lần đầu) và khởi động container:**
  ```powershell
  docker compose up -d --build
  ```
- **Khởi động nhanh các lần sau (không cần build lại):**
  ```powershell
  docker compose up -d
  ```
- **Kiểm tra trạng thái container:**
  ```powershell
  docker compose ps
  ```
- **Dừng container sau khi làm xong:**
  ```powershell
  docker compose down
  ```

## 4. Cách mở Jupyter Notebook & kiểm thử môi trường

1. Sau khi chạy `docker compose up -d`, mở trình duyệt và truy cập:
   - JupyterLab: `http://localhost:8888/lab`
   - Giao diện Jupyter Notebook cổ điển: `http://localhost:8888/tree`
   *(Không yêu cầu token/mật khẩu do chỉ lắng nghe trên `127.0.0.1`).*
2. Mở tệp `notebooks/test_env.ipynb` và chọn **Run All Cells** để xác nhận:
   - `Spark version: 3.5.3`
   - `Default parallelism: 2`
   - Không phát sinh lỗi khi import `pyspark`, `pandas`, `matplotlib`, `seaborn`.
3. Khi đang chạy job Spark, có thể theo dõi Spark UI tại `http://localhost:4040`.
