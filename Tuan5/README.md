# Tuần 5 · Phân loại sản phẩm với Spark MLlib

[← Tuần 4](../Tuan4/) · [Trang chính](../README.md) · [Báo cáo](2001230161_NguyenTienDat_Tuan4_Tuan5.docx) · [Mã huấn luyện](app.py)

Một triệu sản phẩm được chia 80/20 với seed 42. Ba đặc trưng là giá, thứ hạng bán hàng và thương hiệu đã mã hóa. Nhãn dự đoán là nhóm đầu tiên sau `Categories`. GBT chỉ chạy trên Books và Home & Kitchen, có Random Forest hai lớp làm mốc so sánh.

## Chạy trên Windows

Cài [môi trường Python](../README.md#cai-dat) và JDK 11. Kiểm tra `javac -version` vì cả hai chương trình dùng đường dẫn của javac để tìm Java. Mở PowerShell **từ thư mục Tuan5**.

```powershell
python ../restore.py amazon
python app.py local
python standalone.py
python charts.py
python bao_cao.py
```

- [app.py](app.py) đọc `../Tuan3/amazon_metadata.csv`. Local dùng hai luồng. [standalone.py](standalone.py) khởi động Master và hai Worker trên cùng máy, huấn luyện rồi dừng các tiến trình đã tạo. Không chạy đồng thời nếu cần so sánh thời gian.
- Trong phiên Standalone, xem [Spark Master](http://127.0.0.1:18080/). Các cổng 17077, 18080–18082 cần trống.
- [local.json](local.json) lưu sáu kết quả và [cluster.json](cluster.json) lưu năm kết quả. Chế độ local có thêm Random Forest 100 cây. Chạy lại sẽ cập nhật các tệp này. [executors.json](executors.json) là ảnh chụp số liệu của lần chạy cũ. Hãy lấy lại dữ liệu của đúng ứng dụng nếu làm báo cáo mới.
- Nếu chỉ cần xem số liệu, mở [độ chính xác](accuracy.png) và [thời gian](timing.png). Lần chạy tham khảo có 799.647 bản ghi huấn luyện và 200.353 bản ghi kiểm tra. Độ chính xác khoảng 6,67% ở 15 lớp, gần mức chọn ngẫu nhiên đều.

## Dùng lại cụm Docker

Cần phục hồi Amazon như trên và dựng image theo [tuần 3](../Tuan3/). Không cần tải DataExpo hoặc cài Pig. CSV được gắn vào cùng đường dẫn trong cả ba container.

```powershell
powershell -ExecutionPolicy Bypass -File .\Cluster.ps1
python charts.py
python bao_cao.py
```

Khi `docker.json` có đủ năm kết quả, [charts.py](charts.py) và [bao_cao.py](bao_cao.py) ưu tiên tệp đó. Nếu muốn quay về Standalone trên Windows, chuyển tệp này ra ngoài thư mục. Cả hai chế độ cần `local.json` đầy đủ để so sánh. Báo cáo tạo mới dùng mẫu DOCX của tuần 3 và tên `2001230161_NguyenTienDat.docx`. Kiểm tra các nhận xét của lần chạy cũ trước khi dùng lại.
