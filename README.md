# NTGroup_Karaoke
# Bài tập lớn môn Công nghệ phần mềm
## Thành viên
| MSSV | Họ tên
|------|--------
| 2351050111 | Đào Thị Kim Ngân
| 2351050165 | Bùi Thiên Hương Thảo
## Mô tả dự án
### 1. Tổng quan dự án
  Hệ thống Đặt phòng hát Karaoke cho phép khách hàng đặt phòng hát và các dịch vụ đi kèm một cách tiện lợi.
### 2. Các chức năng chính và ràng buộc của hệ thống
#### Đặt phòng hát: 
- Người dùng phải đăng nhập.
- Không được đặt trùng giờ với phòng khác.
- Tối đa 15 người/phòng.
#### Gọi dịch vụ đi kèm: 
- Khách hàng đanng sử dụng phòng có thể gọi thêm đồ ăn, đồ uống trong thời gian hát.
- Hoá đơn dịch vụ được cập nhật tự động.
- Mỗi món đều có giá niêm yết và số lượng tồn kho.
#### Thanh toán: 
- Sau khi hát xong, nhân viên thu ngân lập hoá đơn tổng gồm tiền hát, dịch vụ và phí VAT(10%).
#### Thống kê doanh thu theo phòng:
- Chủ quan có thể theo dõi doanh thu từng phòng theo ngày, tuần, tháng hoặc khoảng thời gian tuỳ chọn.
- Biểu đồ thể hiện xu hướng sử dụng của các phòng.
#### Quản lý khách hàng thân thiết: 
- Khách hàng có ≥ 10 lượt đặt phòng/tháng sẽ được cấp thẻ giảm giá 5%.
- Lịch sử sử dụng thẻ giảm giá được ghi nhận lại.

## Các công nghệ sử dụng 

### Backend: Python & Flask Framework
+ Xây dựng, kiểm tra các ràng buộc dữ liệu, ràng buộc hệ thống.
+ Điều hướng luồng dữ liệu
+ Quản lý phiên đăng nhập
+ Tích hợp cổng thanh toán

### Frontend: HTML5, CSS3, JavaScript
+ Xây dựng giao diện hệ thống trực quan
+ Cập nhật các thông tin phù hợp dựa trên lựa chọn của người dùng.

### Database: MySQLWorkbench
+ Lưu trữ toàn bộ thông tin về phòng hát, các loại dịch vụ đi kèm, hóa đơn.
+ Sử dụng cơ chế khóa dữ liệu để đảm bảo tính toàn vẹn khi có nhiều người thực hiện đặt phòng cùng lúc.
 
### Hệ thống thanh toán: Zalo Gateway
+ Hệ thống thực hiện chuyển hướng người dùng sang giao diện thanh toán an toàn của ZaloPAY.
+ Sau khi người dùng thực hiện giao dịch, ZaloPay sẽ gửi kết quả trả về, từ đó hệ thống sẽ trả về thông báo phù hợp cho người dùng.


#### Cảm ơn bạn đã đọc!
