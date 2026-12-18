# Big Data · Thực hành xử lý dữ liệu lớn

**Nguyễn Tiến Đạt · 2001230161**  
Năm tuần thực hành từ truy vấn PySpark đến vận hành HDFS, phân tích chuyến bay và huấn luyện mô hình phân loại trên Spark MLlib.

[Chọn bài](#tuan) · [Cài đặt](#cai-dat) · [Khôi phục dữ liệu](#du-lieu) · [Dọn dung lượng](#don-dep) · [Bài kiểm tra](KiemTra/)

<a id="tuan"></a>
## Chọn bài thực hành

Mở từng mục để xem cách bắt đầu. Các lệnh trong phần này chạy từ thư mục gốc sau khi cài môi trường tương ứng.

<details>
<summary><strong>Tuần 1 · PySpark, DataFrame và lazy evaluation</strong></summary>

Phân tích các chuyến taxi New York theo giờ và quãng đường, đối chiếu RDD với DataFrame. Notebook tự tải Parquet và chạy trên Google Colab.

[Hướng dẫn tuần 1](Tuan1/README.md) · [Mở notebook](Tuan1/BTVN1_NguyenTienDat_2001230161.ipynb)

</details>

<details>
<summary><strong>Tuần 2 · Phân tích 541.909 dòng Online Retail</strong></summary>

Tách từ khóa, làm sạch giao dịch, tính doanh thu và so sánh tài nguyên. Bản báo cáo sử dụng Colab local cho câu 1 và 9.

[Hướng dẫn tuần 2](Tuan2/README.md) · [Notebook](Tuan2/BigData_Tuan2_Colab_2001230161.ipynb) · [Báo cáo](Tuan2/2001230161_NguyenTienDat_Tuan2.pdf)

</details>

<details>
<summary><strong>Tuần 3 · Hadoop HDFS, YARN và Spark Standalone</strong></summary>

Dựng cụm Docker gồm một Master và hai Worker. Kiểm tra block, bản sao và chạy WordCount. Có thể chạy riêng bài 1 và 3 nếu chưa cần dữ liệu chuyến bay.

```powershell
powershell -ExecutionPolicy Bypass -File .\Tuan3\run.ps1 1
powershell -ExecutionPolicy Bypass -File .\Tuan3\run.ps1 2
powershell -ExecutionPolicy Bypass -File .\Tuan3\run.ps1 3
```

[Hướng dẫn tuần 3](Tuan3/README.md) · [Báo cáo](Tuan3/2001230161_NguyenTienDat_Tuan3.docx) · [Minh chứng](Tuan3/ketqua/20261218_204129/)

</details>

<details>
<summary><strong>Tuần 4 · Apache Pig và độ trễ chuyến bay</strong></summary>

Tuần 4 dùng lại HDFS của tuần 3. Bài 4–7 tổng hợp theo tháng, hãng và sân bay. Bài 8 vẽ hai biểu đồ. Kết quả lưu sẵn được tính bằng pandas để đối chiếu. Muốn tạo kết quả Pig, chạy bài 1–2 tuần 3 trước.

```powershell
powershell -ExecutionPolicy Bypass -File .\Tuan4\Tuan4.ps1
```

[Hướng dẫn tuần 4](Tuan4/README.md) · [Pig Latin](Tuan4/tuan4.pig) · [Báo cáo](Tuan4/2001230161_NguyenTienDat_Tuan3_Tuan4.docx) · [Biểu đồ tháng](Tuan4/doi_chieu/thang.png)

</details>

<details>
<summary><strong>Tuần 5 · Phân loại một triệu sản phẩm với MLlib</strong></summary>

So sánh Decision Tree, Random Forest và Logistic Regression trên 15 nhóm sản phẩm. GBT dùng hai lớp và có Random Forest làm mốc. Có thể chạy local độc lập với Hadoop và Pig.

```powershell
python restore.py amazon
Set-Location Tuan5
python app.py local
```

[Hướng dẫn tuần 5](Tuan5/README.md) · [Mã nguồn](Tuan5/app.py) · [Báo cáo](Tuan5/2001230161_NguyenTienDat_Tuan4_Tuan5.docx) · [Kết quả so sánh](Tuan5/accuracy.png)

</details>

<a id="cai-dat"></a>
## Cài đặt sau khi clone

```powershell
git clone https://github.com/Tienndat2306/Big_Data.git
Set-Location Big_Data
```

| Nhu cầu | Môi trường |
|---|---|
| Mở báo cáo, xem biểu đồ | Trình đọc PDF, Word và trình duyệt |
| Tuần 1–2 | Google Colab, không cần cài Docker |
| Chạy cụm tuần 3–4 | PowerShell, Docker Desktop ở chế độ Linux containers và Docker Compose v2 |
| Khôi phục CSV | Python 3.11 trở lên, chỉ dùng thư viện chuẩn |
| Tạo Word, biểu đồ và chạy MLlib trên Windows | Python 3.11, JDK 11 có `javac` trong PATH, thư viện bên dưới |
| Bài kiểm tra | [Docker và JupyterLab riêng](KiemTra/README.md) |

Để cài thư viện trên Windows, chạy tại thư mục gốc. Mỗi lần mở PowerShell mới, kích hoạt lại môi trường trước khi chạy Python.

```powershell
py -3.11 -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
```

Nếu PowerShell chặn kích hoạt, dùng trực tiếp `.\.venv\Scripts\python.exe` cho các lệnh Python. Các tệp PowerShell gọi `python` từ PATH. Hãy chạy chúng trong môi trường đã kích hoạt.

<a id="du-lieu"></a>
## Khôi phục dữ liệu

[restore.py](restore.py) đọc các phần nén trong [datasets](datasets/), giải nén ngay trên máy và đối chiếu SHA-256 trước khi đặt CSV vào đúng thư mục. Nếu tệp hiện có khác bản gốc, chương trình dừng để tránh ghi đè. Giữ nguyên tên và vị trí các thư mục vì tuần 4 và 5 dùng chung tài nguyên của tuần 3.

```powershell
python restore.py all
```

| Lệnh khôi phục riêng | Tệp đích | Dùng cho |
|---|---|---|
| `python restore.py amazon` | `Tuan3/amazon_metadata.csv` | MLlib tuần 5 |
| `python restore.py retail` | `KiemTra/data/Retail_Orders_606k.csv` | Bài kiểm tra |
| `python restore.py shop` | `Tuan3/shop_transactions.csv` | Dữ liệu bổ sung |
| `python restore.py ecommerce` | `Tuan3/ecommerce_products.csv` | Dữ liệu bổ sung |

**DataExpo 1987–1996** cần tải riêng từ [Harvard Dataverse](https://dataverse.harvard.edu/dataset.xhtml?persistentId=doi:10.7910/DVN/HG7NV7). Lệnh bài 2 tuần 3 tự tải, giải nén và nạp mười tệp lên HDFS. Nếu chỉ cần dữ liệu cho pandas, chạy `python Tuan3/download.py --dest Tuan3/dataexpo`. Tải lại phụ thuộc kết nối mạng và nguồn dữ liệu còn hoạt động.

## Chạy bài kiểm tra

Khôi phục dữ liệu Retail trước. Nếu đang chạy cụm tuần 3, dừng cụm đó để nhường cổng 4040.

```powershell
python restore.py retail
docker compose -f KiemTra/compose.yaml up -d --build
```

Mở [JupyterLab](http://localhost:8888), chọn notebook trong [KiemTra/notebooks](KiemTra/notebooks/). Dữ liệu Parquet được tạo khi chạy notebook. Tham khảo [từ điển dữ liệu](KiemTra/TU_DIEN_DU_LIEU.md).

<a id="don-dep"></a>
## Dọn dung lượng và phục hồi

1. Clone repo vào một thư mục khác. Mở báo cáo, kiểm tra ảnh và chạy `python restore.py all` tại bản clone. Sao lưu riêng mọi thay đổi chưa commit, kết quả Pig mới và dữ liệu tự bổ sung.
2. Xem `docker system df` để phân biệt image, volume và build cache. Nếu chỉ tạm nghỉ, dùng `docker compose -f Tuan3/compose.yaml stop` để giữ HDFS.
3. Khi chấp nhận tạo lại toàn bộ HDFS, dùng các lệnh dưới đây từ gốc dự án. Lệnh đầu xóa container và các volume của cụm tuần 3, bao gồm kết quả Pig chỉ còn trên HDFS.

```powershell
docker compose -f Tuan3/compose.yaml down -v
docker image rm tuan3-lab:3.5.3
```

4. Để dựng lại, chạy bài 1 và 2 tuần 3. Tệp CSV trong `Tuan3/dataexpo` nằm ngoài volume. Nếu giữ lại thư mục này, lần sau không cần tải lại các năm đã đủ dữ liệu.

Docker Desktop có thể giữ dung lượng trống bên trong đĩa ảo WSL. Dung lượng ổ C tăng thực tế phụ thuộc cả các dự án khác. Không xóa trực tiếp `docker_data.vhdx`.

## Cấu trúc và kết quả

Các bài làm nằm trong `Tuan1` đến `Tuan5`. Thư mục `KiemTra` có môi trường riêng. Git theo dõi tài liệu, notebook, mã, các bản dữ liệu nén và kết quả tham khảo. [Quy tắc loại trừ](.gitignore) bỏ qua cache, tệp tạm, CSV đã giải nén và đầu ra có thể tái tạo. Khi chạy lại, hãy kiểm tra `git status` trước khi commit vì một số script cập nhật bảng và biểu đồ tham khảo.
