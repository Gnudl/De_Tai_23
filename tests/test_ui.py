import gc
import tempfile
import time
import tkinter as tk
import unittest
from datetime import datetime, timedelta
from unittest.mock import patch

from models.candidate import Candidate
from models.job_position import JobPosition
from services.auth_service import AuthService
from services.file_manager import FileManager
from services.job_crawler import JobCrawler
from services.recruitment_mgr import RecruitmentManager
from giaodienTkinter.account_dialogs import DoiMatKhauDialog, TaoTaiKhoanDialog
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

        self.admin = self.auth.dang_nhap("admin", "admin123")
        self.job = JobPosition("DEV_PY", "Python Developer", "IT", 20000000, 35000000, 2,
                               requirements="Python, SQL")
        self.manager.them_vi_tri(self.job)
        self.candidate = Candidate("C01", "Nguyễn Văn An", "an@example.com", "0912345678",
                                   "DEV_PY", 2, Candidate.STATUS_DAT_OFFER, 90,
                                   source="Giới thiệu", cccd="001098012345")
        self.manager.them_uv(self.candidate)

    def tearDown(self):
        self.tmp.cleanup()
        # Don rac Tk o luong chinh, tranh bi don trong luong crawl
        gc.collect()

    def test_01_khoi_tao_cua_so_dang_nhap(self):
        win = LoginWindow(self.auth, lambda u: None)
        win.withdraw()
        self.assertIn("Đăng Nhập", win.title())
        win.destroy()

    def test_02_cua_so_chinh_admin_va_staff(self):
        admin_win = MainWindow(self.auth, self.manager, self.crawler, self.admin, lambda: None)
        admin_win.withdraw()
        self.assertIn("Role: Admin", admin_win.lbl_statusbar.cget("text"))
        self.assertNotEqual(str(admin_win.tab_candidates.btn_delete["state"]), "disabled")
        self.assertNotEqual(str(admin_win.btn_interview_delete["state"]), "disabled")
        admin_win.destroy()

        staff = self.auth.dang_nhap("staff", "staff123")
        staff_win = MainWindow(self.auth, self.manager, self.crawler, staff, lambda: None)
        staff_win.withdraw()
        self.assertIn("Role: Staff", staff_win.lbl_statusbar.cget("text"))
        self.assertEqual(str(staff_win.tab_candidates.btn_add["state"]), "disabled")
        # Staff duoc cap nhat ho so (sang loc CV) nen nut Cap nhat van bat
        self.assertNotEqual(str(staff_win.tab_candidates.btn_update["state"]), "disabled")
        self.assertEqual(str(staff_win.tab_candidates.btn_delete["state"]), "disabled")
        self.assertEqual(str(staff_win.btn_interview_delete["state"]), "disabled")
        staff_win.destroy()

    def test_03_nap_ung_vien_va_dong_bo_tab(self):
        win = MainWindow(self.auth, self.manager, self.crawler, self.admin, lambda: None)
        win.withdraw()
        self.assertEqual(len(win.notebook.tabs()), 5)
        self.assertIn("C01", win.tab_candidates.tree.get_children())
        self.assertEqual(win.tab_candidates.lbl_count.cget("text"), "Hiển thị 1 / 1 ứng viên")

        # Them ung vien moi va kiem tra tab Lich phong van + tab Thong ke tu dong bo
        c2 = Candidate("C02", "Trần Bình", "binh@example.com", "0987654321", "DEV_PY", source="Mạng xã hội")
        self.manager.them_uv(c2)
        win.tab_candidates.lam_moi()

        interview_options = list(win.cbo_interview_candidate["values"])
        self.assertTrue(any("C02 - Trần Bình" in opt for opt in interview_options))
        self.assertEqual(len(win.source_tree.get_children()), 2)
        self.assertIn("Tổng hồ sơ: 2", win.lbl_stats_summary.cget("text"))

        # Kiem tra tim kiem tuc thi va dong dem so luong
        win.tab_candidates.ent_search.insert(0, "bình")
        win.tab_candidates._khi_go_tim()
        self.assertEqual(list(win.tab_candidates.tree.get_children()), ["C02"])
        self.assertEqual(win.tab_candidates.lbl_count.cget("text"), "Hiển thị 1 / 2 ứng viên")
        win.destroy()

    def test_04_the_uv_cap_nhat_va_xoa_trang(self):
        root = tk.Tk()
        root.withdraw()
        card = CandidateCard(root)
        card.pack()

        card.cap_nhat_uv(self.candidate)
        self.assertEqual(card.lbl_name.cget("text"), "Nguyễn Văn An")
        self.assertEqual(card.lbl_cccd.cget("text"), "001098012345")
        self.assertEqual(card.lbl_status.cget("text"), Candidate.STATUS_DAT_OFFER)

        card.xoa_trang()
        self.assertEqual(card.lbl_name.cget("text"), "Chưa chọn ứng viên")
        root.destroy()

    def test_05_bieu_do_pheu_va_ve_canvas(self):
        self.assertEqual(FunnelCanvas.SEQUENTIAL_STAGES[-1], "Đạt/Offer")
        root = tk.Tk()
        root.withdraw()
        canvas = FunnelCanvas(root, width=400, height=220)
        canvas.pack()

        # Du lieu rong khong gay loi
        canvas.dat_so_lieu({"total": 0, "stages": [], "hired_cont": 0, "rejected_cont": 0, "hire_rate": 0.0})
        self.assertGreater(len(canvas.find_all()), 0)

        # Du lieu that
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
        canvas.dat_so_lieu(stats)
        self.assertGreater(len(canvas.find_all()), 5)
        root.destroy()

    def test_06_crawl_khong_treo_gd(self):
        win = MainWindow(self.auth, self.manager, self.crawler, self.admin, lambda: None)
        win.withdraw()

        def gia_lap_tai_cham(*args, **kwargs):
            time.sleep(0.4)
            return True, [{"job_id": "1", "title": "Python Dev"}], "OK"

        with patch.object(self.crawler, "lay_tin_it", side_effect=gia_lap_tai_cham):
            start = time.perf_counter()
            win.bat_dau_crawl()
            elapsed = time.perf_counter() - start
            self.assertLess(elapsed, 0.1)
            self.assertEqual(str(win.btn_crawl["state"]), "disabled")

        win.destroy()

    def test_07_rang_buoc_ngay_pv(self):
        win = MainWindow(self.auth, self.manager, self.crawler, self.admin, lambda: None)
        win.withdraw()
        today = datetime.today().date()
        self.assertEqual(win.ent_interview_date["mindate"], today)

        # Thu tao lich moi voi ngay qua khu -> bi chan va khong luu
        yesterday = today - timedelta(days=1)
        win.ent_interview_id.insert(0, "I_PAST")
        win.cbo_interview_candidate.set("C01 - Nguyễn Văn An")
        win.ent_interviewer.insert(0, "Trưởng nhóm")
        win.ent_interview_date.config(mindate=yesterday)
        win.ent_interview_date.set_date(yesterday)

        with patch("giaodienTkinter.main_window.messagebox.showerror") as mock_err:
            win.luu_lich_pv()
            mock_err.assert_called_once()
            self.assertIn("hôm nay", mock_err.call_args[0][1])
        self.assertEqual(len(self.manager.lay_lich_pv()), 0)

        # Tao lich moi voi ngay hom nay -> luu thanh cong
        win.ent_interview_date.set_date(today)
        with patch("giaodienTkinter.main_window.messagebox.showinfo"):
            win.luu_lich_pv()
        self.assertEqual(len(self.manager.lay_lich_pv()), 1)
        win.destroy()

    def test_08_click_o_pheu_hien_popup(self):
        # Kiem tra mau gradient xanh nhat sang dam
        self.assertEqual(FunnelCanvas.STAGE_COLORS[0], "#DBEAFE")
        self.assertEqual(FunnelCanvas.STAGE_COLORS[-1], "#1E3A8A")

        c_loai = Candidate("C02", "Lê Loại", "loai@example.com", "0987654321",
                           "DEV_PY", 1, Candidate.STATUS_LOAI, 35, source="Khác")
        self.manager.them_uv(c_loai)

        win = MainWindow(self.auth, self.manager, self.crawler, self.admin, lambda: None)
        win.withdraw()

        popup_all = win.hien_chi_tiet_pheu("Nộp hồ sơ")
        self.assertEqual(len(popup_all.detail_tree.get_children()), 2)
        popup_all.destroy()

        popup_offer = win.hien_chi_tiet_pheu("Đạt/Offer")
        self.assertEqual(len(popup_offer.detail_tree.get_children()), 1)
        popup_offer.destroy()

        popup_loai = win.hien_chi_tiet_pheu("Loại")
        self.assertEqual(len(popup_loai.detail_tree.get_children()), 1)
        popup_loai.destroy()
        win.destroy()

    def test_09_tao_tai_khoan_va_doi_mat_khau(self):
        win = MainWindow(self.auth, self.manager, self.crawler, self.admin, lambda: None)
        win.withdraw()
        with patch("giaodienTkinter.account_dialogs.messagebox") as hop_thoai:
            # Admin tao tai khoan nhan vien moi
            dialog = TaoTaiKhoanDialog(win, self.auth)
            du_lieu = {"ma": "U03", "ten": "Nhân viên Mới", "email": "moi@example.com",
                       "sdt": "0911222333", "user": "nv_moi", "mat_khau": "matkhau123",
                       "nhap_lai": "matkhau123"}
            for khoa, gia_tri in du_lieu.items():
                dialog.o_nhap[khoa].insert(0, gia_tri)
            dialog.khi_luu()
            self.assertTrue(hop_thoai.showinfo.called)

            # Dang nhap bang tai khoan moi roi doi mat khau
            self.auth.dang_xuat()
            self.assertIsNotNone(self.auth.dang_nhap("nv_moi", "matkhau123"))
            dialog_mk = DoiMatKhauDialog(win, self.auth)
            dialog_mk.ent_cu.insert(0, "matkhau123")
            dialog_mk.ent_moi.insert(0, "matkhaumoi456")
            dialog_mk.ent_nhap_lai.insert(0, "matkhaumoi456")
            dialog_mk.khi_luu()
            self.assertFalse(hop_thoai.showerror.called)

        self.auth.dang_xuat()
        self.assertIsNone(self.auth.dang_nhap("nv_moi", "matkhau123"))
        self.assertIsNotNone(self.auth.dang_nhap("nv_moi", "matkhaumoi456"))
        win.destroy()

    def test_10_staff_khong_tao_duoc_tai_khoan(self):
        staff = self.auth.dang_nhap("staff", "staff123")
        win = MainWindow(self.auth, self.manager, self.crawler, staff, lambda: None)
        win.withdraw()
        self.assertEqual(win.menu_system.entrycget("Tạo tài khoản", "state"), "disabled")
        self.assertEqual(win.menu_system.entrycget("Đổi mật khẩu", "state"), "normal")
        # Du co mo hop thoai bang cach khac, tang dich vu van chan Staff
        with patch("giaodienTkinter.account_dialogs.messagebox") as hop_thoai:
            dialog = TaoTaiKhoanDialog(win, self.auth)
            du_lieu = {"ma": "U04", "ten": "Người Lạ", "email": "la@example.com",
                       "sdt": "0911222444", "user": "nguoi_la", "mat_khau": "matkhau123",
                       "nhap_lai": "matkhau123"}
            for khoa, gia_tri in du_lieu.items():
                dialog.o_nhap[khoa].insert(0, gia_tri)
            dialog.khi_luu()
            self.assertTrue(hop_thoai.showerror.called)
            dialog.destroy()
        win.destroy()


if __name__ == "__main__":
    unittest.main()
