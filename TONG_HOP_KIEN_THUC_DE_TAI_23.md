# Tổng Hợp Kiến Thức, Cách Viết Code, Quy Trình Làm Việc & Phân Tích Đề Tài 23

> **Đề tài 23**: Hệ thống quản lý tuyển dụng (Python + Tkinter + JSON/CSV + PyInstaller)  
> **Thư mục dự án**: `D:\vibe coding\recruitment_system_tkinter\recruitment_system`  
> **Kho GitHub**: `https://github.com/Gnudl/De_Tai_23`

---

## 1. Phân tích bài toán & Thiết kế Đề tài 23

### 1.1. Quy trình nghiệp vụ tuyển dụng (8 bước)
1. **Quản lý vị trí tuyển dụng**: Tạo vị trí với mã, tiêu đề, phòng ban, khoảng lương, chỉ tiêu (`quota`), yêu cầu và trạng thái (`Đang tuyển` / `Tạm dừng` / `Đã đóng`). Chỉ vị trí `Đang tuyển` mới nhận hồ sơ mới.
2. **Tiếp nhận hồ sơ ứng viên**: Nhập thông tin cá nhân (họ tên, email, SĐT, CCCD), vị trí ứng tuyển, kinh nghiệm, nguồn hồ sơ.
3. **Sàng lọc CV**: Hồ sơ mới mặc định ở trạng thái `Nộp hồ sơ` → chuyển sang `Duyệt CV` hoặc `Loại`.
4. **Lập lịch phỏng vấn vòng 1**: Chọn ngày bằng `DateEntry` (không chọn ngày quá khứ khi tạo mới/đổi lịch), kiểm tra trùng lịch.
5. **Đánh giá vòng 1**: Nhập điểm (`0–100`), nhận xét và kết quả (`Đạt` / `Không đạt` / `Cần phỏng vấn lại`), tự động đồng bộ trạng thái sang hồ sơ ứng viên.
6. **Phỏng vấn vòng 2 & kết luận**: Chỉ ứng viên `Đạt` vòng 1 mới được tạo lịch vòng 2. Khi `Đạt` vòng 2 và vị trí còn chỉ tiêu (`quota`), trạng thái tự chuyển sang `Đạt/Offer`.
7. **Tra cứu & thống kê**: Tìm kiếm tức thì (tên / SĐT / CCCD), lọc theo vị trí & trạng thái, xem phễu tuyển dụng 5 bước trên `Canvas` (click từng giai đoạn mở popup chi tiết) và bảng thống kê tỷ lệ đạt theo nguồn.
8. **Lưu trữ, xuất báo cáo & mở rộng**: Tự động ghi JSON an toàn + sao lưu `.bak`, xuất CSV (`utf-8-sig`) và thu thập tin IT từ API Remotive.

### 1.2. Phân quyền hai vai trò
| Chức năng | Admin | Staff |
|---|:---:|:---:|
| Thêm / sửa / xóa Vị trí tuyển dụng | Có | Không (chỉ xem) |
| Thêm / sửa / xóa Hồ sơ ứng viên | Có | Không (chỉ xem) |
| Tìm kiếm, lọc, xem `CandidateCard`, xuất CSV | Có | Có |
| Lập lịch phỏng vấn & chấm điểm / cập nhật kết quả | Có | Có |
| Xóa lịch phỏng vấn (chưa có kết quả) | Có | Không |
| Xem biểu đồ phễu, thống kê nguồn, Crawl tin IT | Có | Có |

> **Nguyên tắc quan trọng**: Phân quyền phải kiểm tra **cả 2 tầng** — giao diện Tkinter khóa nút (`disabled`) để người dùng dễ thấy, đồng thời tầng `services/` (`_can_admin()`, `_can_dang_nhap()`) chặn trực tiếp bằng `PermissionError` để không thể gọi lách qua code.

### 1.3. Các ràng buộc dữ liệu & nghiệp vụ cốt lõi
- **Email (`Person`)**: Regex `^[a-zA-Z0-9_.+-]+@[a-zA-Z0-9-]+(?:\.[a-zA-Z0-9-]+)+$`.
- **Số điện thoại VN (`Person`)**: 10 chữ số, đúng đầu số di động VN `^(03|05|07|08|09)\d{8}$`.
- **CCCD chuẩn Việt Nam (`Candidate`)**:
  - Đủ 12 chữ số (`^\d{12}$`).
  - 3 chữ số đầu thuộc 63 mã tỉnh/thành hợp lệ (`VALID_PROVINCE_CODES`: `001`–`096`).
  - Chữ số thứ 4 là mã thế kỷ/giới tính thuộc `0, 1, 2, 3` (`0/1`: thế kỷ 20, `2/3`: thế kỷ 21).
  - 2 chữ số thứ 5–6 quy đổi năm sinh phải `<=` năm hiện tại.
  - Không được trùng CCCD giữa các ứng viên trong `RecruitmentManager`.
- **Dữ liệu số**: Chặn số âm, `NaN` và `Infinity` bằng `math.isfinite()`.
- **Phỏng vấn & Toàn vẹn dữ liệu**:
  - Ngày giờ chuẩn hóa về `dd/MM/YYYY HH:MM`.
  - Bắt buộc đạt vòng 1 mới lập lịch vòng 2; chống trùng lịch cùng người phỏng vấn & thời điểm.
  - Không vượt chỉ tiêu `quota` khi lên `Đạt/Offer`.
  - Không xóa vị trí còn ứng viên; không xóa lịch PV đã có kết quả; không xóa ứng viên đã có lịch sử PV.

---

## 2. Kiến thức Python & Kỹ thuật áp dụng trong dự án

### 2.1. Lập trình hướng đối tượng (OOP) trong `models/`
- **Trừu tượng & Kế thừa**: `Person(ABC)` định nghĩa `@abstractmethod` gồm `to_dict()` và `hien_vai_tro()`. `Candidate(Person)` và `User(Person)` kế thừa để tái sử dụng thông tin cá nhân và ghi đè (override) theo nghiệp vụ riêng.
- **Đóng gói & Kiểm tra dữ liệu**: Dùng `@property` và `@setter` để mọi thao tác gán giá trị (kể cả trong `__init__` hay khi sửa) đều đi qua bước kiểm tra hợp lệ.
- **Chuyển đổi dữ liệu**: Dùng `to_dict()` khi ghi JSON và `@classmethod from_dict(cls, data)` khi đọc JSON để dựng lại đối tượng.
- **Dataclass**: `Interview` dùng `@dataclass` kết hợp `__post_init__()` để tự kiểm tra toàn bộ ràng buộc ngay sau khi khởi tạo.

### 2.2. Lưu trữ JSON an toàn & Sao lưu (`services/file_manager.py`)
- **Mở tệp an toàn**: Luôn dùng `with open(..., encoding="utf-8")`.
- **Ghi nguyên tử (Atomic Write)**:
  1. Nếu tệp cũ có dữ liệu, gọi `tao_sao_luu()` copy sang `backups/` (kèm timestamp + bản `.bak` mới nhất).
  2. Ghi dữ liệu mới vào tệp tạm `.tmp` trong cùng thư mục (`tempfile.mkstemp`).
  3. Gọi `flush()` và `os.fsync()` để đẩy dữ liệu xuống đĩa, sau đó đọc xác minh lại cú pháp JSON.
  4. Hoán đổi nguyên tử bằng `os.replace(temp_path, abs_path)`. Nếu lỗi thì dọn tệp tạm, tệp gốc giữ nguyên.
- **Xử lý lỗi khi đọc (`doc_json`)**:
  - Chưa tồn tại → tạo tệp mặc định `[]`.
  - Tệp rỗng (0 byte) → trả về `[]`.
  - Hỏng cú pháp (`json.JSONDecodeError`) → gọi `tim_sao_luu_moi()` tự phục hồi từ bản `.bak` hợp lệ gần nhất; nếu không có thì phát sinh `JSONCorruptedError` và **không ghi đè** tệp gốc.
- **Đường dẫn tương thích `.exe`**: Hàm `lay_thu_muc_goc()` kiểm tra `getattr(sys, "frozen", False)` để khi đóng gói `.exe` vẫn đọc/ghi đúng thư mục `data/`, `backups/`, `output/` nằm cạnh file `.exe`.

### 2.3. Bảo mật mật khẩu (`services/auth_service.py`)
- Không bao giờ lưu mật khẩu dạng văn bản thuần.
- Dùng `hashlib.pbkdf2_hmac("sha256", ..., salt, 100000)` với salt ngẫu nhiên 16 byte từ `secrets.token_hex(16)`, lưu dưới dạng `pbkdf2_sha256$<iterations>$<salt>$<hash>`.
- Đối chiếu mật khẩu bằng `hmac.compare_digest()` để tránh lỗi rò rỉ thời gian (timing attack).

### 2.4. Xuất tệp CSV tương thích Excel (`services/recruitment_mgr.py`)
- Mở tệp với `encoding="utf-8-sig"` (UTF-8 có BOM) và `newline=""` để Microsoft Excel hiển thị đúng tiếng Việt có dấu và không bị dòng trắng xen kẽ.

### 2.5. Giao diện Tkinter (`giaodienTkinter/`)
- **Tách lớp UI và Nghiệp vụ**: Các màn hình chỉ thu thập input, gọi `services/` và hiển thị kết quả/lỗi bằng `messagebox`.
- **Quy tắc bố cục ổn định**: Bên trong mỗi `LabelFrame` chỉ dùng `grid()`; các khung ngoài dùng `pack()` (tránh lỗi trộn `pack()` và `grid()` trong cùng container).
- **Điều hướng hiện đại**: Dùng `Hidden.TNotebook` (ẩn thanh tab) kết hợp thanh Menu phía trên để chuyển mượt 5 màn hình.
- **Component tùy biến**:
  - `CandidateCard`: Thẻ tóm tắt hồ sơ cập nhật ngay khi click vào bảng `Treeview`.
  - `FunnelCanvas`: Vẽ biểu đồ phễu bằng `Canvas` với dải màu xanh `#DBEAFE` → `#1E3A8A`, gắn `tag_bind("<Button-1>", ...)` cho từng ô để mở popup `Toplevel` hiển thị danh sách ứng viên ở giai đoạn tương ứng.
  - `tkcalendar.DateEntry`: Chọn ngày trực quan chuẩn `dd/MM/YYYY`, chặn `mindate = hôm nay` khi tạo lịch mới nhưng vẫn cho phép chấm điểm lịch cũ.

### 2.6. Đa luồng không treo giao diện (`services/job_crawler.py` & `main_window.py`)
- Gọi mạng (`urllib.request.urlopen`) chạy trong luồng nền `threading.Thread(..., daemon=True)`.
- Không bao giờ cập nhật widget Tkinter trực tiếp từ luồng phụ — đẩy kết quả vào `queue.Queue`, rồi luồng chính định kỳ kiểm tra bằng `self.after(100, self._kt_hang_doi_crawl)` để cập nhật bảng.

### 2.7. Kiểm thử tự động (`tests/`)
- Dùng `unittest` kết hợp `tempfile.TemporaryDirectory` để mỗi test chạy trên dữ liệu sạch, không ảnh hưởng dữ liệu thật.
- Dùng `unittest.mock.patch` để giả lập API mạng (`urlopen`) và `messagebox` trong test UI mà không cần internet hay bấm tay.
- Bộ kiểm thử gồm **30 test**: 22 test nghiệp vụ (`test_recruitment_flow.py`) + 8 test giao diện (`test_ui.py`).

### 2.8. Đóng gói `.exe` bằng PyInstaller
- Dùng chế độ `--onefile --windowed` qua file cấu hình `QuanLyTuyenDung.spec`.
- Bắt buộc khai báo `hiddenimports=['babel.numbers']` (vì `tkcalendar` nạp động module này) và `datas` cho ảnh logo + icon cửa sổ.
- Đặt `--distpath .` để xuất `QuanLyTuyenDung.exe` nằm ngay cạnh `main.py` và thư mục `data/`.

---

## 3. Cách viết code & Quy ước đặt tên của dự án

1. **Kiến trúc phân tầng rõ ràng**:
   - `models/`: Chỉ chứa dữ liệu và validation của từng thực thể.
   - `services/`: Chứa nghiệp vụ, phân quyền, đọc/ghi tệp, thống kê, crawl API.
   - `giaodienTkinter/`: Chỉ chứa giao diện và xử lý sự kiện người dùng.
   - `tests/`: Chứa unit test và script demo.
2. **Quy ước đặt tên hàm tiếng Việt ngắn gọn, dễ đọc**:
   - **Giữ nguyên tên chuẩn Python/OOP**: `to_dict`, `from_dict`, `main`, `__init__`, `__str__`, `__post_init__`, `setUp`, `tearDown`.
   - **Viết tắt các từ đại trà, dễ đoán**:
     - `kiem_tra_` → `kt_` (`kt_mat_khau`, `_kt_hang_doi_crawl`)
     - `danh_sach` → `ds` (`lay_ds_uv`, `lay_ds_vi_tri`)
     - `ung_vien` → `uv` (`them_uv`, `sua_uv`, `xoa_uv`, `tim_uv`, `loc_uv`, `tim_uv_theo_ma`, `cap_nhat_uv`)
     - `phong_van` → `pv` (`lay_lich_pv`, `luu_lich_pv`, `xoa_lich_pv`, `_tao_tab_pv`)
     - `giao_dien` → `gd` (`ap_dung_gd`, `_tao_gd`)
     - `gia_tri` → `gt` (`nhap_gt`), `ban_sao_luu` → `sao_luu` (`tao_sao_luu`, `tim_sao_luu_moi`, `phuc_hoi_sao_luu`)
   - **Giữ nguyên từ khó viết tắt**: `vi_tri`, `thong_ke`, `tai_khoan`, `mat_khau`, `pheu`, `nguon`.
3. **Phong cách code gọn, dễ đọc**:
   - Không dùng type annotations phức tạp (`-> Optional[List[...]]`) để sinh viên dễ đọc và bảo vệ đồ án.
   - Mọi `# comment` và docstring viết **tiếng Việt không dấu** (tránh lỗi hiển thị trên các editor/terminal khác nhau).
   - Giữ nguyên **khóa JSON** (`person_id`, `full_name`, `cccd`, `position_id`...) để tương thích hoàn toàn với dữ liệu đã lưu.
   - Nhãn giao diện và thông báo lỗi giữ **tiếng Việt có dấu chuẩn**.

---

## 4. Quy trình làm việc & Kinh nghiệm xử lý thực tế

### 4.1. Quy trình thêm hoặc sửa một tính năng (từ trong ra ngoài)
1. **Model (`models/`)**: Thêm thuộc tính, `@property`/`@setter` và validation (ví dụ thêm `cccd` chuẩn VN vào `Candidate`, cập nhật `to_dict`/`from_dict`).
2. **Service (`services/`)**: Thêm kiểm tra nghiệp vụ (chống trùng CCCD, tìm kiếm theo CCCD, thêm cột CCCD vào `CSV_HEADERS`).
3. **UI / CLI (`giaodienTkinter/`, `main_cli.py`)**: Bổ sung ô nhập liệu, cột bảng `Treeview`, thẻ `CandidateCard`.
4. **Kiểm thử (`tests/`)**: Viết thêm unit test cho trường hợp hợp lệ + lỗi + biên, chạy toàn bộ 30 test bảo đảm 100% PASS.
5. **Đóng gói & Phát hành**: Build lại `QuanLyTuyenDung.exe` bằng PyInstaller, kiểm tra `git status`, `git commit` và `git push origin main`.

### 4.2. Các lỗi thực tế đã gặp và cách xử lý
- **GitHub push lỗi SSL (`SEC_E_UNTRUSTED_ROOT`) trên Windows**: Chuyển `http.sslbackend` sang `openssl` trong `.git/config`.
- **GitHub push từ shell không tương tác bị treo/báo lỗi đăng nhập**: Dùng `git push origin main` trực tiếp trong cửa sổ PowerShell tương tác của người dùng để Windows Git Credential Manager xác thực.
- **Đóng gói `.exe` bị thiếu module của `tkcalendar`**: Thêm `hiddenimports=['babel.numbers']` vào `QuanLyTuyenDung.spec`.
- **Đóng gói `.exe` không đọc đúng thư mục `data/`**: Sửa `lay_thu_muc_goc()` kiểm tra `sys.frozen` và lấy `os.path.dirname(sys.executable)`.

### 4.3. Quy trình đối chiếu & hoàn thiện Báo cáo Word (`.docx`)
1. **Phân tích định dạng file gốc bằng `python-docx`** trước khi sửa: kiểm tra khổ giấy A4, lề (`2.5 / 2.5 / 3.5 / 2.5 cm`), font mặc định `docDefaults` (`Times New Roman 13 pt`), giãn dòng (`1.3`), thụt đầu dòng (`1.27 cm`), hệ thống `Heading 1–4` và `Caption` dùng `SEQ` field.
2. **Đối chiếu báo cáo với mã nguồn thực tế** để lập danh sách thiếu/lệch (`KIEM_TRA_BAO_CAO.md`): phát hiện các mục chưa có (Tkinter UI, CCCD, 30 unit test, `.exe`), tên hàm/lớp cũ (`JobPosting` → `JobPosition`), lỗi đánh số mục lục (`1.4`, `1.6.1`, thiếu `3.2`), lỗi nhầm nhãn Hình/Bảng.
3. **Bảo toàn tuyệt đối trang bìa**: Giữ nguyên Section 0 (2 trang bìa) và Section 1 (Mục lục, Danh mục hình, Danh mục bảng), bật `<w:updateFields w:val="true"/>` để Word tự cập nhật số trang khi mở.
4. **Đánh dấu rõ vị trí chèn ảnh**: Đặt khung nét đứt `[CHÈN ẢNH TẠI ĐÂY]` kèm ghi chú chụp ảnh cụ thể cho từng Hình (`Hình 1`–`Hình 17`) để nhóm dễ hoàn thiện bản in cuối cùng.

---

## 5. Bộ lệnh thực hành nhanh (Windows PowerShell)

```powershell
# 1. Di chuyen vao thu muc du an
cd "D:\vibe coding\recruitment_system_tkinter\recruitment_system"

# 2. Cai dat thu vien phu thuoc
python -m pip install -r requirements.txt

# 3. Chay ung dung giao dien Tkinter
python main.py

# 4. Chay phien ban dong lenh CLI
python main_cli.py

# 5. Chay toan bo 30 unit test tu dong
python -m unittest discover -s tests -p "test_*.py" -v

# 6. Dong goi lai file QuanLyTuyenDung.exe dat canh main.py
pyinstaller --noconfirm --clean --distpath . QuanLyTuyenDung.spec

# 7. Day code len GitHub
git add -A
git commit -m "Cap nhat du an"
git push origin main
```
