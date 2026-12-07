# Rà Soát Thiếu Sót & Sai Lệch Của `BaoCaoTienDo.docx` So Với Dự Án Hoàn Thiện

> **Dự án đối chiếu**: `recruitment_system` (Đề tài 23 – Hệ thống quản lý tuyển dụng)  
> **Mục đích**: Tổng hợp đầy đủ các phần còn thiếu, các nội dung đã cũ/lệch so với mã nguồn mới nhất, và các lỗi trình bày trong bản `BaoCaoTienDo.docx` để nhóm chỉnh sửa thành **Báo cáo đồ án cuối kỳ hoàn chỉnh**.

---

## 1. Các nội dung ĐÃ HOÀN THIỆN trong code nhưng CHƯA CÓ trong báo cáo

### 1.1. Giao diện đồ họa Tkinter (`giaodienTkinter/`)
Báo cáo hiện chỉ mới nêu định hướng, chưa có mục thiết kế giao diện, mô tả từng màn hình và ảnh chụp thực tế:
- [ ] **Cửa sổ đăng nhập (`giaodienTkinter/login_window.py`)**: Form đăng nhập tài khoản/mật khẩu, nút hiện/ẩn mật khẩu, hiển thị logo (`bieutuongCT.png`) và icon cửa sổ (`bieutuongCT(ico).ico`).
- [ ] **Cửa sổ chính (`giaodienTkinter/main_window.py`)**:
  - Thanh Menu điều hướng 5 màn hình (`Hidden.TNotebook` ẩn thanh tab mặc định).
  - Thanh trạng thái hiển thị người dùng đang đăng nhập và vai trò (`Role: Admin` / `Role: Staff`).
  - Phân quyền giao diện (tự khóa các nút thêm/sửa/xóa khi đăng nhập bằng tài khoản `Staff`).
- [ ] **Tab Quản lý Ứng viên (`giaodienTkinter/candidate_view.py`)**:
  - Form nhập/sửa đầy đủ (bao gồm trường **CCCD**).
  - Bảng `Treeview` danh sách ứng viên.
  - Thanh tìm kiếm tức thì theo tên / SĐT / CCCD, kết hợp bộ lọc theo vị trí và trạng thái, kèm dòng đếm số lượng (`Hiển thị X / Y ứng viên`).
  - Nút Xuất CSV theo danh sách đang lọc/toàn bộ.
  - Thẻ xem nhanh thông tin hồ sơ `CandidateCard` (`giaodienTkinter/custom_widgets.py`).
- [ ] **Tab Quản lý Vị trí tuyển dụng**: Thêm/sửa/xóa vị trí, kiểm tra không xóa vị trí còn ứng viên liên kết.
- [ ] **Tab Lịch phỏng vấn**:
  - Chọn ngày bằng `tkcalendar.DateEntry` (ràng buộc `mindate = hôm nay` khi tạo mới/đổi ngày, vẫn cho phép chấm điểm các lịch đã diễn ra).
  - Chọn giờ/phút, vòng phỏng vấn (1 hoặc 2), người phỏng vấn, nhập điểm & kết quả, tự đồng bộ trạng thái ứng viên.
- [ ] **Tab Thống kê & Phễu tuyển dụng (`giaodienTkinter/funnel_canvas.py`)**:
  - Vẽ biểu đồ phễu 5 giai đoạn bằng `Canvas` (gradient xanh `#DBEAFE` → `#1E3A8A`).
  - **Click trực tiếp vào từng ô phễu** để mở cửa sổ popup xem danh sách ứng viên thuộc giai đoạn đó.
  - Bảng thống kê hiệu quả tuyển dụng theo từng nguồn ứng viên (tổng hồ sơ, số đạt, tỷ lệ đạt).
- [ ] **Tab Crawl tin tuyển dụng IT (`services/job_crawler.py`)**:
  - Lấy tin từ API bằng đa luồng (`threading` + `queue`) để không treo giao diện.
  - Lưu dữ liệu đã lấy vào `data/crawled_jobs.json` và tự nạp lại khi mở ứng dụng.
- [ ] **Theme & Widget tùy biến (`giaodienTkinter/custom_widgets.py`)**: Style Modern Light (`clam`, font `Segoe UI`), `CandidateCard`.

### 1.2. Thuộc tính và ràng buộc CCCD Việt Nam của ứng viên
- [ ] Bổ sung thuộc tính `cccd` vào **Chương 1** (phân tích yêu cầu & ràng buộc dữ liệu), **Chương 2** (Bảng 1, Bảng 2, Bảng 5 – Model `Candidate`, Sơ đồ lớp Hình 1, mẫu JSON `candidates.json`), và **Chương 3** (kiểm thử & xuất CSV).
- [ ] Mô tả rõ quy tắc kiểm tra CCCD chuẩn Việt Nam trong `models/candidate.py`:
  - Đủ 12 chữ số.
  - 3 chữ số đầu thuộc 63 mã tỉnh/thành hợp lệ (`001`–`096`).
  - Chữ số thứ 4 là mã thế kỷ/giới tính (`0`–`3`).
  - 2 chữ số tiếp theo là năm sinh hợp lệ (không vượt quá năm hiện tại).
- [ ] Bổ sung ràng buộc **chống trùng CCCD** trong `RecruitmentManager`, tìm kiếm ứng viên theo CCCD và cột `CCCD` khi xuất CSV.

### 1.3. Cài đặt & chạy thử các nghiệp vụ còn lại ở Chương 3
Báo cáo hiện mới trình bày CRUD ứng viên/vị trí và `FileManager`, còn thiếu phần cài đặt + kết quả chạy thử cho:
- [ ] **Xác thực & phân quyền (`services/auth_service.py`)**: băm mật khẩu `PBKDF2-SHA256` kèm salt (`bam_mat_khau`, `kt_mat_khau`), tạo tài khoản, đổi mật khẩu, chặn quyền `Staff` tại tầng service.
- [ ] **Luồng phỏng vấn 2 vòng (`models/interview.py`, `services/recruitment_mgr.py`)**:
  - Bắt buộc đạt vòng 1 mới được lập lịch vòng 2.
  - Chống trùng lịch phỏng vấn theo người phỏng vấn và thời điểm.
  - Kiểm tra chỉ tiêu (`quota`) khi chuyển ứng viên sang `Đạt/Offer`.
  - Chặn xóa lịch sử phỏng vấn và ứng viên đã có lịch phỏng vấn.
- [ ] **Thống kê phễu (`thong_ke_pheu`), thống kê nguồn (`thong_ke_nguon`) và Crawl tin IT (`lay_tin_it`)**.

### 1.4. Đóng gói file thực thi `.exe`
- [ ] Dự án đã đóng gói thành công file `QuanLyTuyenDung.exe` (đặt cùng thư mục `main.py`, cấu hình trong `QuanLyTuyenDung.spec` bằng PyInstaller `--onefile --windowed`, nhúng icon và `babel.numbers` cho `tkcalendar`).
- [ ] Cần sửa lại mục **3.1.2** và **3.7.2.2** (đang ghi *"tạm thời chạy bằng file main"* / *"chưa kiểm tra bản đóng gói"*).

### 1.5. Bộ kiểm thử tự động (30 Unit Tests)
- [ ] Báo cáo mới dừng ở 4 script demo và Bảng 13 (16 case lý thuyết).
- [ ] Cần bổ sung kết quả chạy bộ `unittest` tự động đạt **30/30 PASS**:
  - `tests/test_recruitment_flow.py`: 22 test (đăng nhập, CRUD, CCCD, phân quyền, phỏng vấn 2 vòng, trùng lịch, quota, JSON hỏng, CSV, API crawl...).
  - `tests/test_ui.py`: 8 test giao diện Tkinter (cửa sổ đăng nhập, phân quyền Admin/Staff, đồng bộ tab, tìm kiếm tức thì, `CandidateCard`, `FunnelCanvas`, crawl không treo UI, ràng buộc ngày `DateEntry`, click phễu mở popup).

### 1.6. Phiên bản dòng lệnh CLI (`main_cli.py`)
- [ ] Bổ sung `main_cli.py` vào cây thư mục và mục hướng dẫn chạy (nếu nhóm muốn giữ như công cụ dự phòng/demo CLI).

---

## 2. Các nội dung ĐÃ CÓ nhưng CŨ / LỆCH so với mã nguồn hiện tại

| Vị trí trong báo cáo | Nội dung hiện tại trong báo cáo | Thực tế trong mã nguồn hiện tại |
|---|---|---|
| **Mục 2.1** (Cấu trúc thư mục) | Ghi `ui/`, `config.py`, `data/backups/`, `tests/test_cases.py`; thiếu `models/interview.py`, `interviews.json`, `crawled_jobs.json`, `QuanLyTuyenDung.exe` | Thư mục UI là `giaodienTkinter/`; không có `config.py`; backup nằm ở `backups/` (gốc dự án); `tests/` gồm `test_recruitment_flow.py`, `test_ui.py` và 4 file `main_*_demo.py`; `data/` có 5 file JSON |
| **Mục 2.3.4 & Hình 1** | Tên lớp ghi `JobPosting` | Tên lớp thực tế là `JobPosition` (`models/job_position.py`) |
| **Mục 2.3.3** (`Candidate`) | Ghi 9 thuộc tính, chưa có `cccd` | Có **10 thuộc tính** (thêm `cccd`) |
| **Mục 2.3.5** (`Interview`) | Bảng 7 ghi `_starts_at` định dạng `dd/mm/yy`; Hình 2 hiển thị `2026-10-20 09:00` | Định dạng chuẩn lưu trữ là `dd/MM/YYYY HH:MM` (vd: `20/10/2026 09:00`) |
| **Mục 2.3, 2.5, 2.6, 2.8 & ảnh code Chương 3** | Tên hàm dùng tiếng Anh cũ (`create_candidate`, `read_json`, `write_json`, `export_candidates_to_csv`, `create_backup`, `get_role_display`...) và có type hints | Đã đổi sang tên tiếng Việt ngắn gọn (`them_uv`, `doc_json`, `ghi_json`, `xuat_csv`, `tao_sao_luu`, `hien_vai_tro`, `kt_mat_khau`...), bỏ type hints, giữ `to_dict`/`from_dict`/`main`, comment tiếng Việt không dấu |
| **Mục 3.5.1** (Xuất CSV) | Mô tả dùng `csv.DictWriter` và có cột `ghi chú`, chưa có `CCCD` | Thực tế dùng `csv.writer`, có cột `CCCD`, không có cột `ghi chú` |
| **Mục 1.6.5** (Thư viện) | Chưa nhắc tới `tkcalendar`, `threading`, `queue`, `urllib.request`, `unittest` | `requirements.txt` yêu cầu `tkcalendar>=1.6.1`; dùng `threading`/`queue`/`urllib.request` cho crawl và `unittest` cho kiểm thử |
| **Cuối báo cáo** (Link GitHub) | `https://github.com/Gnudl/recruitment_system` | Repo hiện tại là `https://github.com/Gnudl/De_Tai_23` |
| **Tiêu đề & Bìa** | Đang là **BÁO CÁO TIẾN ĐỘ**, ngày tháng để trống `tháng....năm 202...` và `năm 20` | Cần cập nhật thành **BÁO CÁO ĐỒ ÁN** (nếu nộp cuối kỳ) và điền đầy đủ tháng/năm |

---

## 3. Các lỗi trình bày, đánh số và chính tả trong bản báo cáo hiện tại

- [ ] **Lỗi Mục lục – Mục `1.4`**: Tiêu đề `1.4. Các yêu cầu chức năng` bị dính liền vào cuối đoạn `1.3.3` nên không hiện trong Mục lục.
- [ ] **Lỗi Mục lục – Mục `1.6.1`**: Có nội dung `1.6.1. Ngôn ngữ Python` trong bài nhưng bị thiếu trong Mục lục (nhảy thẳng từ `1.6` sang `1.6.2`).
- [ ] **Thiếu mục `3.2`**: Chương 3 nhảy từ `3.1` sang `3.3` (mục `3.2` trong bảng phân công là *"Cài đặt, chạy thử các lớp dữ liệu"* nhưng chưa có trong thân bài).
- [ ] **Nhầm nhãn Hình thành Bảng**: Trong Danh mục hình và nội dung mục `3.5.2`, `3.6.2`, có 4 hình ảnh bị đặt nhãn nhầm là `Bảng 10`, `Bảng 11`, `Bảng 12`, `Bảng 13` (đáng lẽ phải là `Hình 10`, `Hình 11`, `Hình 12`, `Hình 13`).
- [ ] **Lệch mô tả ở Bảng 10 (mục 2.6.1)**:
  - Hàng `create_backup(filepath)` đang bị điền nhầm mô tả của `find_latest_valid_backup`.
  - Hàng `find_latest_valid_backup(filepath)` đang bị điền nhầm mô tả xuất CSV.
- [ ] **Bảng 13 (mục 3.7.1)**: Thiếu cột **Kết quả thực tế** (hiện mới có 4 cột: STT, Chức năng, Dữ liệu/tình huống, Kết quả mong đợi).
- [ ] **Mục `2.3.3`**: Liệt kê lặp phương thức `from_dict` 2 lần (một lần viết `from_dict(data: dict)`, một lần viết sai chính tả `from_dict(cs,data)`).
- [ ] **Lỗi chính tả nhỏ**:
  - `_qouta` (Bảng 6) → sửa thành `_quota`.
  - `form_dict` (Sơ đồ Hình 1) → sửa thành `from_dict`.
  - `2.2-2.2` (Bảng phân công công việc) → sửa thành `2.1-2.2`.
  - `tháng....năm 20` (Bìa 2) → điền đủ `tháng ... năm 2026`.
  - Ảnh `Bảng 12. CSV khi xuất`: cột Số điện thoại trong Excel bị hiển thị dạng khoa học `9.12E+08` do cột hẹp (nên kéo rộng cột hoặc format Text trước khi chụp lại ảnh).
