# Tuần 1 · Phân tích chuyến taxi với PySpark

[Trang chính](../README.md) · [Tuần 2 →](../Tuan2/) · [Notebook](BTVN1_NguyenTienDat_2001230161.ipynb) · [Đề bài](Phieu_Bai_Tap_Ve_Nha_BigData_Tuan1.pdf)

## Chạy trên Google Colab

1. Mở [Google Colab](https://colab.research.google.com/), chọn **File → Open notebook → GitHub** và nhập `Tienndat2306/Big_Data`. Chọn đúng notebook có tiền tố `BTVN1_`. Nếu đã clone, có thể chọn **Upload**.
2. Dùng runtime Python CPU. Ô đầu cài PySpark và tải dữ liệu Yellow Taxi tháng 01/2024 từ [NYC TLC](https://d37ci6vzurychx.cloudfront.net/trip-data/yellow_tripdata_2024-01.parquet).
3. Đặt `MSSV` trước khi chạy **Runtime → Run all**. Giữ `2001230161` để đối chiếu với kết quả lưu trong notebook.
4. Lưu bản sao có đầu ra và bốn phần nhận xét. Khi runtime hết hạn, chạy lại từ ô tải dữ liệu.

## Đọc kết quả

| Nhiệm vụ | Kết quả tham khảo |
|---|---|
| Lọc theo giờ, quãng đường và tiền chuyến | K = 13, D = 3, có 38.953 chuyến |
| So sánh RDD và DataFrame | Đếm giá trị thiếu và âm trước khi tính tổng doanh thu theo số khách |
| Lazy evaluation | So sánh thời gian khai báo phép biến đổi và thời gian gọi `.show()` |

Ô mô phỏng phép cộng với `None` chủ động bắt ngoại lệ. Thời gian chạy phụ thuộc tài nguyên Colab. Xem thêm [hướng dẫn chi tiết](Huong_Dan_BTVN1.md).
