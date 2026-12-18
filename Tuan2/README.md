# Tuần 2 · Online Retail với Spark

[← Tuần 1](../Tuan1/) · [Trang chính](../README.md) · [Tuần 3 →](../Tuan3/)

[Notebook Colab](BigData_Tuan2_Colab_2001230161.ipynb) · [Báo cáo PDF](2001230161_NguyenTienDat_Tuan2.pdf) · [Phiếu thực hành](Phieu_Bai_Tap_Thuc_Hanh_BigData_Tuan2_Ubuntu.pdf)

## Tái tạo kết quả

1. Tải notebook vào [Google Colab](https://colab.research.google.com/) với runtime Python CPU.
2. Chọn **Runtime → Run all**. Ô đầu cài PySpark 3.5.1 và tải [Online Retail](https://raw.githubusercontent.com/databricks/Spark-The-Definitive-Guide/master/data/retail-data/all/online-retail-dataset.csv) về `/opt/spark/data/retail.csv`.
3. Các ô `%%writefile` tạo ba chương trình Python trong cùng thư mục. Chạy những ô này trước các lệnh `spark-submit`.
4. Ô cuối nén thư mục `/content/out` thành `ketqua_tuan2.zip`. Nếu trình duyệt chặn tải tự động, tải tệp từ thanh **Files** trước khi kết thúc runtime.

| Câu | Nội dung | Tệp đầu ra trong ZIP |
|---|---|---|
| 2 | Kiểu dữ liệu, 541.909 dòng ban đầu | `cau2_output.txt` |
| 3–4 | Top từ khóa, thống kê số lượng bằng RDD | `cau3_cau4_output.txt` |
| 5–8 | Làm sạch, tính thành tiền, tổng hợp theo quốc gia | `cau5_8_output.txt`, `ketqua_quocgia.csv` |
| 9 | So sánh hai cấu hình local | `cau9_thoigian.txt` |

Báo cáo ghi nhận 530.104 dòng sạch. Câu 1 và 9 dùng Colab local nên thiếu minh chứng Master UI của cụm thật. Câu 10 nằm trong phần tự luận của PDF. Nếu bảng kết quả rỗng, mở các tệp `*_err.log` để xem lỗi Spark.
