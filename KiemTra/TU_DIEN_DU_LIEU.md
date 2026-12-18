# Từ điển dữ liệu và quy ước nghiệp vụ
Dữ liệu mô phỏng phục vụ kiểm tra, không phải giao dịch thực tế. 606.000 dòng dữ liệu (không tính tiêu đề), 14 cột. UTF-8, phân cách dấu phẩy, số thập phân dùng dấu chấm. Một dòng là một đơn hàng một nhóm hàng; bản ghi lặp có thể xuất hiện. Thời gian đặt hàng trong năm 2025; thời gian giao có thể sang 2026. Tất cả thời gian là giờ Việt Nam, không chứa múi giờ. Ô rỗng là thiếu dữ liệu.

| Trường | Kiểu kỳ vọng | Ý nghĩa và miền hợp lệ |
|---|---|---|
| order_id | string | Mã đơn hàng, khóa nghiệp vụ; bắt buộc và duy nhất sau xử lý trùng |
| customer_id | string | Mã khách ẩn danh, có thể xuất hiện nhiều lần |
| order_time | timestamp | Thời điểm đặt, định dạng yyyy-MM-dd HH:mm:ss |
| delivered_time | timestamp | Thời điểm giao; bắt buộc với DELIVERED và RETURNED, không trước order_time; phải rỗng với CANCELLED |
| city | string | Thành phố đích: HCM, HN, DN, CT, HP, BD; lần lượt TP.HCM, Hà Nội, Đà Nẵng, Cần Thơ, Hải Phòng, Bình Dương theo quy ước mô phỏng |
| warehouse_id | string | Mã kho xuất hàng; không dùng tự suy diễn city để điền thiếu nếu không nêu giả định |
| category | string | Electronics, Home, Fashion, Books, Beauty |
| quantity | integer | Số sản phẩm, > 0 |
| unit_price_vnd | long/decimal | Giá một sản phẩm, VND, > 0 |
| discount_rate | decimal | Tỷ lệ giảm giá hàng hóa, từ 0 đến 1 |
| shipping_fee_vnd | long/decimal | Phí vận chuyển, VND, >= 0; bằng 0 là hợp lệ |
| status | string | DELIVERED, CANCELLED, RETURNED |
| payment_method | string | COD, CARD, EWALLET |
| promised_days | integer | Số ngày giao cam kết, > 0, tính từ order_time |

## Quy tắc tính chỉ số
- Giá trị hàng sau giảm = quantity × unit_price_vnd × (1 − discount_rate).
- Doanh thu ghi nhận trong bài = giá trị hàng sau giảm + shipping_fee_vnd, chỉ với DELIVERED. CANCELLED và RETURNED ghi nhận 0. Đây là quy ước giản lược, không phải lợi nhuận; không có dữ liệu chi phí, thuế và hoàn phí.
- Dùng Decimal khi tính tiền, làm tròn 2 chữ số sau dấu thập phân khi trình bày.
- Đơn hợp lệ là đơn thỏa các quy tắc cần thiết sau chuẩn hóa và xử lý trùng; đơn CANCELLED/RETURNED hợp lệ vẫn được tính vào tổng đơn hợp lệ.
- Thời gian giao (ngày) = (delivered_time − order_time) / 86400 giây. Trễ khi thời gian này > promised_days, không làm tròn trước khi so sánh.
- Tỷ lệ giao trễ = số đơn DELIVERED giao trễ / tổng đơn DELIVERED có thông tin thời gian hợp lệ. Báo cáo cả tử số và mẫu số.
- Tỷ lệ hủy/hoàn = số đơn CANCELLED/RETURNED tương ứng chia tổng đơn hợp lệ trong cùng nhóm.
- Phân nhóm theo tháng dựa trên order_time. Phải khai báo phạm vi dữ liệu cho từng chỉ số. Không tự gộp hủy và hoàn thành một trạng thái.
- Chuẩn hóa khoảng trắng và chữ hoa/thường được phép. Ngoài ra sinh viên tự lựa chọn xử lý, phải giải thích và lượng hóa. Không mặc định điền giá bằng 0 hoặc coi phí vận chuyển 0 là lỗi.
