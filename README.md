# Hệ thống quản lý tuyển dụng

Chương trình có giao diện Tkinter (`giaodienTkinter/`). Các lớp dữ liệu nằm trong `models/`,
các thao tác nghiệp vụ và lưu trữ nằm trong `services/`.

## Cách chạy

Mở terminal tại thư mục chứa file `main.py`:

```powershell
python main.py
```

Bản menu dòng lệnh cũ vẫn còn trong `main_cli.py` (`python main_cli.py`).

Cũng có thể mở `main.py` trong VS Code và chọn **Run Python File in Terminal**.
Đường dẫn dữ liệu được tính từ vị trí file, không phụ thuộc thư mục terminal.
Cài thư viện giao diện ngày tháng trước khi chạy:

```powershell
python -m pip install -r requirements.txt
```

Chương trình dùng Tkinter đi kèm Python; Pillow là tùy chọn.
Đã kiểm thử với Python 3.14.

Tài khoản mặc định nếu chưa thay đổi:

- Quản trị viên: `admin` / `admin123`.
- Nhân viên: `staff` / `staff123`.

Giao diện: đăng nhập -> các tab Ứng viên, Vị trí tuyển dụng, Lịch phỏng vấn và Crawl tin IT.
Lịch phỏng vấn dùng DateEntry, ngày hiển thị theo `dd/MM/YYYY`. Thống kê nguồn ứng viên
và tỷ lệ đạt mở từ nút dưới biểu đồ phễu.
Tài khoản mặc định chỉ được tạo khi danh sách tài khoản rỗng.
Nếu xóa thư mục `data/`, lần chạy sau chương trình tự tạo lại thư mục dữ liệu và hai tài khoản mặc định (danh sách ứng viên, vị trí bắt đầu rỗng).

## Tài khoản và mật khẩu

- Mọi vai trò: menu **Hệ thống -> Đổi mật khẩu**, nhập mật khẩu cũ, mật khẩu mới (từ 8 ký tự) và nhập lại.
- Chỉ Admin: menu **Hệ thống -> Tạo tài khoản** để cấp tài khoản cho nhân viên mới
  (mã tài khoản, họ tên, email, số điện thoại, tên đăng nhập, mật khẩu, vai trò).
- Mật khẩu được băm bằng PBKDF2-HMAC-SHA256 kèm salt riêng, không lưu dạng chữ thường.

## Phân quyền

- Admin: thêm, sửa, xóa ứng viên; quản lý vị trí tuyển dụng; xóa lịch phỏng vấn; tạo tài khoản.
- Staff: xem, tìm kiếm, lọc, cập nhật hồ sơ (sàng lọc CV), lập lịch và chấm phỏng vấn,
  xem thống kê, xuất CSV, crawl tin; không được thêm hoặc xóa ứng viên.
- Không thể chọn trạng thái "Đạt/Offer" khi vị trí đã đủ chỉ tiêu.

## Nguồn dữ liệu crawl

Tab Crawl lấy tin từ API công khai của Remotive (https://remotive.com). Dữ liệu thuộc về Remotive,
chương trình ghi rõ nguồn trên giao diện. Nên gọi ít lần (README của Remotive khuyến nghị tối đa
vài lần mỗi ngày) và đối chiếu điều khoản trên trang của họ trước khi dùng cho mục đích khác.

## Đối chiếu yêu cầu đề tài

- Quản lý vị trí và yêu cầu tuyển dụng: thêm, sửa, xem, xóa; có kiểm tra ứng viên đang tham chiếu.
- Tiếp nhận hồ sơ: thêm, sửa, tìm kiếm, lọc và xuất CSV.
- Lập lịch và cập nhật kết quả phỏng vấn theo từng vòng; kiểm tra trùng lịch và điều kiện vào vòng 2.
- Thống kê pipeline bằng Canvas và thống kê tổng hồ sơ, số đạt, tỷ lệ đạt theo nguồn.
- Giao diện dùng Treeview, DateEntry, Canvas, CandidateCard; phân quyền Admin/Staff.
- Email và điện thoại được kiểm tra định dạng; điểm, kinh nghiệm, lương và chỉ tiêu có ràng buộc.
- Dữ liệu JSON/CSV mẫu nằm trong `data/` và `tests/`; kiểm thử tự động chạy bằng lệnh bên dưới.

Các lớp chính: `Candidate`, `JobPosition`, `Interview`, `User`; nghiệp vụ trong
`RecruitmentManager` và `AuthService`; đọc, ghi, sao lưu JSON trong `FileManager`.

## Sử dụng menu

- Chọn số tương ứng rồi nhập thông tin theo hướng dẫn.
- Khi sửa, để trống để giữ giá trị hiện tại.
- Ngày phỏng vấn có dạng `dd/MM/YYYY HH:MM`.
- Chỉ nhập `y` khi muốn xác nhận xóa, ghi đè CSV hoặc phục hồi dữ liệu.
- Dữ liệu được lưu tự động sau mỗi thao tác thành công.
- Admin quản lý vị trí, hồ sơ, tài khoản và sao lưu. Staff được xem, tìm kiếm,
  xuất dữ liệu và thao tác phỏng vấn theo kiểm tra quyền trong services.
- Lấy tin tuyển dụng từ API cần kết nối Internet.

Các nhóm chức năng: vị trí tuyển dụng; ứng viên; tìm kiếm và lọc; lịch và kết quả
phỏng vấn; thống kê; xuất CSV; đọc JSON; sao lưu và phục hồi; tài khoản.

## Thư mục

```text
main.py
models/
services/
data/
backups/
tests/
output/       (được tạo khi xuất CSV theo đường dẫn mặc định)
```

Sao lưu nằm tại `backups/`, không phải `data/backups/`.
Phục hồi dùng dữ liệu trước lần ghi đè, có thể mất cập nhật cuối.

## Chạy kiểm thử

```powershell
python -m unittest discover -s tests -p "test_*.py" -v
```

Các bài kiểm thử tự động dùng thư mục tạm. API trong kiểm thử được mô phỏng,
không gọi mạng thực tế.

Các file demo để chụp ảnh báo cáo:

```powershell
python tests/main_model_demo.py
python tests/main_recruitment_demo.py
python tests/main_json_demo.py
python tests/main_csv_demo.py
python tests/main_backup_demo.py
```

Demo JSON, CSV và backup lưu kết quả riêng dưới `tests/`.
