import tempfile
import time
import tkinter as tk
import unittest
from unittest.mock import patch

from models.candidate import Candidate
from models.job_position import JobPosition
from services.auth_service import AuthService
from services.file_manager import FileManager
from services.job_crawler import JobCrawler
from services.recruitment_mgr import RecruitmentManager
from giaodienTkinter.candidate_view import CandidateView
from giaodienTkinter.custom_widgets import CandidateCard
from giaodienTkinter.funnel_canvas import FunnelCanvas
from giaodienTkinter.login_window import LoginWindow
from giaodienTkinter.main_window import MainWindow


class UITests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.fm = FileManager(base_dir=self.tmp.name)
        self.auth = AuthService(self.fm)
        self.manager = RecruitmentManager(self.fm, auth_service=self.auth)
        self.crawler = JobCrawler(self.fm)

        self.admin = self.auth.login("admin", "admin123")
        self.job = JobPosition("DEV_PY", "Python Developer", "IT", 20000000, 35000000, 2,
                               requirements="Python, SQL")
        self.manager.create_job(self.job)
        self.candidate = Candidate("C01", "Nguyễn Văn An", "an@example.com", "0912345678",
                                   "DEV_PY", 2, Candidate.STATUS_DAT_OFFER, 90,
                                   source="Giới thiệu", cccd="001098012345")
        self.manager.create_candidate(self.candidate)

    def tearDown(self):
        self.tmp.cleanup()

    def test_01_login_window_init(self):
        win = LoginWindow(self.auth, lambda u: None)
        win.withdraw()
        self.assertIn("Đăng Nhập", win.title())
        win.destroy()

    def test_02_main_window_admin_and_staff(self):
        admin_win = MainWindow(self.auth, self.manager, self.crawler, self.admin, lambda: None)
        admin_win.withdraw()
        self.assertIn("Role: Admin", admin_win.lbl_statusbar.cget("text"))
        self.assertNotEqual(str(admin_win.tab_candidates.btn_delete["state"]), "disabled")
        self.assertNotEqual(str(admin_win.btn_interview_delete["state"]), "disabled")
        admin_win.destroy()

        staff = self.auth.login("staff", "staff123")
        staff_win = MainWindow(self.auth, self.manager, self.crawler, staff, lambda: None)
        staff_win.withdraw()
        self.assertIn("Role: Staff", staff_win.lbl_statusbar.cget("text"))
        self.assertEqual(str(staff_win.tab_candidates.btn_add["state"]), "disabled")
        self.assertEqual(str(staff_win.tab_candidates.btn_update["state"]), "disabled")
        self.assertEqual(str(staff_win.tab_candidates.btn_delete["state"]), "disabled")
        self.assertEqual(str(staff_win.btn_interview_delete["state"]), "disabled")
        staff_win.destroy()

    def test_03_candidate_view_loads_and_syncs_tabs(self):
        win = MainWindow(self.auth, self.manager, self.crawler, self.admin, lambda: None)
        win.withdraw()
        self.assertEqual(len(win.notebook.tabs()), 5)
        self.assertIn("C01", win.tab_candidates.tree.get_children())
        self.assertEqual(win.tab_candidates.lbl_count.cget("text"), "Hiển thị 1 / 1 ứng viên")

        # Thêm ứng viên mới và kiểm tra tab Lịch phỏng vấn + tab Thống kê tự đồng bộ
        c2 = Candidate("C02", "Trần Bình", "binh@example.com", "0987654321", "DEV_PY", source="Mạng xã hội")
        self.manager.create_candidate(c2)
        win.tab_candidates.refresh_all()

        interview_options = list(win.cbo_interview_candidate["values"])
        self.assertTrue(any("C02 - Trần Bình" in opt for opt in interview_options))
        self.assertEqual(len(win.source_tree.get_children()), 2)
        self.assertIn("Tổng hồ sơ: 2", win.lbl_stats_summary.cget("text"))

        # Kiểm tra Live search và dòng đếm số lượng
        win.tab_candidates.ent_search.insert(0, "bình")
        win.tab_candidates._on_live_search()
        self.assertEqual(list(win.tab_candidates.tree.get_children()), ["C02"])
        self.assertEqual(win.tab_candidates.lbl_count.cget("text"), "Hiển thị 1 / 2 ứng viên")
        win.destroy()

    def test_04_candidate_card_update_and_clear(self):
        root = tk.Tk()
        root.withdraw()
        card = CandidateCard(root)
        card.pack()

        card.update_candidate(self.candidate)
        self.assertEqual(card.lbl_name.cget("text"), "Nguyễn Văn An")
        self.assertEqual(card.lbl_cccd.cget("text"), "001098012345")
        self.assertEqual(card.lbl_status.cget("text"), Candidate.STATUS_DAT_OFFER)

        card.clear()
        self.assertEqual(card.lbl_name.cget("text"), "Chưa chọn ứng viên")
        root.destroy()

    def test_05_funnel_canvas_stages_and_draw(self):
        self.assertEqual(FunnelCanvas.SEQUENTIAL_STAGES[-1], "Đạt/Offer")
        root = tk.Tk()
        root.withdraw()
        canvas = FunnelCanvas(root, width=400, height=220)
        canvas.pack()

        # Dữ liệu rỗng không gây lỗi
        canvas.set_statistics({"total": 0, "stages": [], "hired_cont": 0, "rejected_cont": 0, "hire_rate": 0.0})
        self.assertGreater(len(canvas.find_all()), 0)

        # Dữ liệu thật
        stats = {
            "total": 1,
            "stages": [
                {"name": "Nộp hồ sơ", "cont": 1, "percentage": 100.0},
                {"name": "Duyệt CV", "cont": 1, "percentage": 100.0},
                {"name": "Phỏng vấn vòng 1", "cont": 1, "percentage": 100.0},
                {"name": "Phỏng vấn vòng 2", "cont": 1, "percentage": 100.0},
                {"name": "Đạt/Offer", "cont": 1, "percentage": 100.0},
            ],
            "hired_cont": 1,
            "rejected_cont": 0,
            "hire_rate": 100.0,
        }
        canvas.set_statistics(stats)
        self.assertGreater(len(canvas.find_all()), 5)
        root.destroy()

    def test_06_crawler_non_blocking(self):
        win = MainWindow(self.auth, self.manager, self.crawler, self.admin, lambda: None)
        win.withdraw()

        def slow_fetch(*args, **kwargs):
            time.sleep(0.4)
            return True, [{"job_id": "1", "title": "Python Dev"}], "OK"

        with patch.object(self.crawler, "fetch_jobs", side_effect=slow_fetch):
            start = time.perf_counter()
            win.do_crawl_jobs()
            elapsed = time.perf_counter() - start
            self.assertLess(elapsed, 0.1)
            self.assertEqual(str(win.btn_crawl["state"]), "disabled")

        win.destroy()

    def test_07_interview_date_constraint(self):
        from datetime import datetime, timedelta

        win = MainWindow(self.auth, self.manager, self.crawler, self.admin, lambda: None)
        win.withdraw()
        today = datetime.today().date()
        self.assertEqual(win.ent_interview_date["mindate"], today)

        # Thử tạo lịch mới với ngày quá khứ -> bị chặn và không lưu
        yesterday = today - timedelta(days=1)
        win.ent_interview_id.insert(0, "I_PAST")
        win.cbo_interview_candidate.set("C01 - Nguyễn Văn An")
        win.ent_interviewer.insert(0, "Trưởng nhóm")
        win.ent_interview_date.config(mindate=yesterday)
        win.ent_interview_date.set_date(yesterday)

        with patch("giaodienTkinter.main_window.messagebox.showerror") as mock_err:
            win.save_interview()
            mock_err.assert_called_once()
            self.assertIn("hôm nay", mock_err.call_args[0][1])
        self.assertEqual(len(self.manager.get_interviews()), 0)

        # Tạo lịch mới với ngày hôm nay -> lưu thành công
        win.ent_interview_date.set_date(today)
        with patch("giaodienTkinter.main_window.messagebox.showinfo"):
            win.save_interview()
        self.assertEqual(len(self.manager.get_interviews()), 1)
        win.destroy()

    def test_08_funnel_stage_click_popup(self):
        # Kiểm tra màu gradient xanh nhạt sang đậm
        self.assertEqual(FunnelCanvas.STAGE_COLORS[0], "#DBEAFE")
        self.assertEqual(FunnelCanvas.STAGE_COLORS[-1], "#1E3A8A")

        c_loai = Candidate("C02", "Lê Loại", "loai@example.com", "0987654321",
                           "DEV_PY", 1, Candidate.STATUS_LOAI, 35, source="Khác")
        self.manager.create_candidate(c_loai)

        win = MainWindow(self.auth, self.manager, self.crawler, self.admin, lambda: None)
        win.withdraw()

        popup_all = win.show_funnel_stage_detail("Nộp hồ sơ")
        self.assertEqual(len(popup_all.detail_tree.get_children()), 2)
        popup_all.destroy()

        popup_offer = win.show_funnel_stage_detail("Đạt/Offer")
        self.assertEqual(len(popup_offer.detail_tree.get_children()), 1)
        popup_offer.destroy()

        popup_loai = win.show_funnel_stage_detail("Loại")
        self.assertEqual(len(popup_loai.detail_tree.get_children()), 1)
        popup_loai.destroy()
        win.destroy()


if __name__ == "__main__":
    unittest.main()
