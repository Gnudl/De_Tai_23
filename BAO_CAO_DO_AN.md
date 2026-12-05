# Báo Cáo Phân Tích, Thiết Kế Lớp, Kiểm Thử & Hướng Dẫn Sử Dụng
## Đề tài 23: Hệ Thống Quản Lý Tuyển Dụng

---

## 1. Phân tích yêu cầu hệ thống

### 1.1. Mục tiêu
Xây dựng ứng dụng desktop bằng **Python Tkinter** theo mô hình **OOP phân tầng** giúp bộ phận nhân sự theo dõi đầy đủ quy trình tuyển dụng: vị trí tuyển dụng và yêu cầu, hồ sơ ứng viên, lịch phỏng vấn qua từng vòng, kết quả đánh giá và thống kê hiệu quả tuyển dụng.

### 1.2. Dữ liệu chính
- **Vị trí tuyển dụng (`data/jobs.json`)**: Mã vị trí, tiêu đề, phòng ban, mức lương tối thiểu/tối đa, chỉ tiêu (`quota`), trạng thái, yêu cầu (`requirements`).
- **Ứng viên (`data/candidates.json`)**: Mã ứng viên, họ tên, email, số điện thoại, vị trí ứng tuyển, số năm kinh nghiệm, trạng thái/vòng tuyển dụng, điểm phỏng vấn, nguồn ứng viên (`source`).
- **Lịch & kết quả phỏng vấn (`data/interviews.json`)**: Mã lịch, mã ứng viên, vòng phỏng vấn (1 hoặc 2), ngày giờ (`dd/MM/YYYY HH:MM`), người phỏng vấn, kết quả (`Chờ đánh giá` / `Đạt` / `Không đạt`), điểm, ghi chú.
- **Tài khoản người dùng (`data/users.json`)**: Thông tin cá nhân, tên đăng nhập, mật khẩu đã băm (`PBKDF2-HMAC-SHA256`), vai trò (`Admin` / `Staff`).
- **Tin tuyển dụng thu thập (`data/crawled_jobs.json`)**: Danh sách tin IT thu thập qua API công khai.
- **Dữ liệu CSV mẫu (`output/danh_sach_ung_vien_mau.csv`)**: File xuất bảng mã `utf-8-sig` mở trực tiếp bằng Excel.

### 1.3. Chức năng & phân quyền
| Chức năng | Admin | Staff |
|---|:---:|:---:|
| Quản lý vị trí tuyển dụng và yêu cầu (Thêm / Sửa / Xóa) | Có | Chỉ xem |
| Tiếp nhận & chỉnh sửa / xóa hồ sơ ứng viên | Có | Chỉ xem |
| Tìm kiếm (tên/SĐT, không phân biệt hoa thường) & Lọc kết hợp | Có | Có |
| Lập lịch phỏng vấn (`DateEntry`) & Cập nhật kết quả từng vòng | Có | Có |
| Xóa lịch phỏng vấn (chưa có kết quả) | Có | Không |
| Xem biểu đồ phễu (`FunnelCanvas`), thẻ `CandidateCard`, thống kê nguồn ứng viên & tỷ lệ đạt | Có | Có |
| Xuất báo cáo CSV (`utf-8-sig`) & Crawl tin IT | Có | Có |

---

## 2. Thiết kế kiến trúc & Thiết kế lớp OOP

### 2.1. Kiến trúc phân tầng
```text
giaodienTkinter/  (LoginWindow, MainWindow, CandidateView, CandidateCard, FunnelCanvas)
        │
        ▼
services/         (AuthService, RecruitmentManager, JobCrawler, FileManager)
        │
        ▼
models/           (Person, Candidate, User, JobPosition, Interview)
        │
        ▼
data/ & backups/  (JSON lưu trữ an toàn + sao lưu tự động .bak)
```

### 2.2. Sơ đồ lớp (Class Diagram)
```mermaid
classDiagram
    class Person {
        <<abstract>>
        -_person_id
        -_full_name
        -_email
        -_phone
        +to_dict()*
        +get_role_display()*
    }
    class Candidate {
        -_position_id
        -_experience_years
        -_status
        -_interview_score
        -_source
        +to_dict()
        +get_role_display()
        +from_dict(data)
    }
    class User {
        -_username
        -_password_hash
        -_role
        +is_admin()
        +is_staff()
        +to_dict()
        +get_role_display()
        +from_dict(data)
    }
    class JobPosition {
        -_position_id
        -_title
        -_department
        -_min_salary
        -_max_salary
        -_quota
        -_status
        -_requirements
        +set_salary_range(min, max)
        +to_dict()
        +from_dict(data)
    }
    class Interview {
        +interview_id
        +candidate_id
        +round_number
        +starts_at
        +interviewer
        +outcome
        +score
        +notes
        +to_dict()
        +from_dict(data)
    }
    Person <|-- Candidate
    Person <|-- User
    JobPosition "1" -- "0..*" Candidate : position_id
    Candidate "1" -- "0..2" Interview : candidate_id
```

### 2.3. Ràng buộc kiểm tra dữ liệu (Validation)
- **Email (`Person`)**: Regex `^[a-zA-Z0-9_.+-]+@[a-zA-Z0-9-]+(?:\.[a-zA-Z0-9-]+)+$`.
- **Số điện thoại VN (`Person`)**: Regex `^(03|05|07|08|09)\d{8}$` (10 chữ số, đúng đầu số di động VN).
- **Ứng viên (`Candidate`)**: `experience_years >= 0`, `0 <= interview_score <= 100`, `status` thuộc 6 trạng thái chuẩn (`Nộp hồ sơ`, `Duyệt CV`, `Phỏng vấn vòng 1`, `Phỏng vấn vòng 2`, `Đạt/Offer`, `Loại`), `source` không rỗng.
- **Vị trí (`JobPosition`)**: `0 <= min_salary <= max_salary`, `quota` là số nguyên dương `> 0`.
- **Phỏng vấn (`Interview`)**: Vòng `1` hoặc `2`, ngày giờ đúng định dạng `dd/MM/YYYY HH:MM`, chống trùng lịch ứng viên và người phỏng vấn, bắt buộc đạt vòng 1 mới lập vòng 2, không vượt chỉ tiêu `quota` khi đạt Offer.
- **Lưu trữ an toàn (`FileManager`)**: Dùng `with`, ghi atomic qua file tạm `.tmp` + `os.fsync()` + `os.replace()`, tự sao lưu `.bak` vào `backups/` trước khi ghi đè, xử lý file 0-byte trả về `[]` và tự phục hồi từ bản `.bak` hợp lệ gần nhất khi JSON hỏng cú pháp.

---

## 3. Kiểm thử hệ thống

Chạy toàn bộ bộ kiểm thử tự động:
```powershell
python -m unittest discover -s tests -p "test_*.py" -v
```

### Kết quả kiểm thử (27/27 PASS)
1. **`tests/test_recruitment_flow.py` (21 tests — PASS)**:
   - Đăng nhập, băm mật khẩu PBKDF2-SHA256, tạo tài khoản & đổi mật khẩu.
   - CRUD ứng viên, kiểm tra trùng ID, kiểm tra vị trí không tồn tại, validate email/SĐT/số âm/NaN/Inf.
   - Phân quyền Staff (không được thêm/sửa/xóa hồ sơ gốc hoặc vị trí, được chấm điểm & cập nhật kết quả phỏng vấn).
   - Quy trình phỏng vấn vòng 1 $\rightarrow$ vòng 2, chống trùng lịch, không xóa lịch sử đã đánh giá, giới hạn theo chỉ tiêu `quota`, định dạng ngày `dd/MM/YYYY HH:MM`.
   - Thống kê nguồn ứng viên & pipeline phễu tuyển dụng, xuất CSV `utf-8-sig`.
   - Xử lý JSON hỏng cú pháp (`JSONCorruptedError`) và chuẩn hóa dữ liệu crawl API.
2. **`tests/test_ui.py` (6 tests — PASS)**:
   - Khởi tạo `LoginWindow` và `MainWindow` cho cả Admin và Staff.
   - Kiểm tra trạng thái nút phân quyền trên giao diện cho Staff và Admin.
   - Kiểm tra đồng bộ danh sách ứng viên từ Tab **Ứng viên** sang Tab **Lịch phỏng vấn**.
   - Kiểm tra `CandidateCard` cập nhật và `clear()`.
   - Kiểm tra `FunnelCanvas` hiển thị đúng 5 tầng (kết thúc bằng `"Đạt/Offer"`), vẽ an toàn với dữ liệu rỗng và dữ liệu thật.
   - Kiểm tra `do_crawl_jobs()` chạy trên worker thread không làm treo giao diện (`< 100ms`).

---

## 4. Hướng dẫn cài đặt và sử dụng

### 4.1. Cài đặt môi trường
Yêu cầu Python 3.10 trở lên (Tkinter đi kèm sẵn với Python). Cài thư viện lịch ngày tháng:
```powershell
python -m pip install -r requirements.txt
```

### 4.2. Khởi chạy chương trình
```powershell
python main.py
```
*(Bản giao diện dòng lệnh cũ có thể chạy bằng `python main_cli.py`.)*

### 4.3. Tài khoản đăng nhập mặc định
- **Quản trị viên (Admin)**: `admin` / `admin123`
- **Nhân viên (Staff)**: `staff` / `staff123`

### 4.4. Hướng dẫn thao tác nhanh
1. **Tab Ứng viên**:
   - Admin điền form bên trái và bấm **Thêm / Cập nhật / Xóa**; bấm **Làm mới form** trước khi thêm mới.
   - Dùng khung **Tìm kiếm và bộ lọc** bên phải để tìm theo tên/SĐT hoặc lọc theo Vị trí + Trạng thái; bấm **Xuất CSV báo cáo** để lưu file Excel.
   - Chọn một dòng trong bảng để xem thẻ **Hồ sơ ứng viên được chọn** (`CandidateCard`) đổi màu viền theo trạng thái.
   - Quan sát **Biểu đồ phễu tuyển dụng** (`FunnelCanvas`) và bấm **Thống kê nguồn ứng viên** để xem tỷ lệ đạt theo từng nguồn.
2. **Tab Vị trí tuyển dụng**:
   - Admin quản lý mã vị trí, tiêu đề, phòng ban, khoảng lương, chỉ tiêu, trạng thái và **Yêu cầu**; không thể xóa vị trí đang có ứng viên ứng tuyển.
3. **Tab Lịch phỏng vấn**:
   - Chọn ứng viên, vòng phỏng vấn (`1` hoặc `2`), chọn ngày bằng **DateEntry**, nhập giờ (`HH:MM`), người phỏng vấn, kết quả và điểm (0–100) rồi bấm **Lưu lịch**. Hệ thống tự động cập nhật trạng thái và điểm của ứng viên ở Tab 1.
4. **Tab Crawl tin IT**:
   - Nhập từ khóa (ví dụ `python`) và bấm **Bắt đầu Crawl** để lấy tin tuyển dụng IT từ API mà không gây treo giao diện.
5. **Đăng xuất / Thoát**:
   - Vào menu **Hệ thống $\rightarrow$ Đăng xuất** để chuyển tài khoản hoặc **Thoát** để đóng ứng dụng.
