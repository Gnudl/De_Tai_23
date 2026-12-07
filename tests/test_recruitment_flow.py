import io
import json
import os
import tempfile
import unittest
from unittest.mock import patch

from models.candidate import Candidate
from models.job_position import JobPosition
from models.interview import Interview
from services.auth_service import AuthService
from services.file_manager import FileManager, JSONCorruptedError
from services.recruitment_mgr import RecruitmentManager
from services.job_crawler import JobCrawler


class RecruitmentFlowTests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.fm = FileManager(base_dir=self.tmp.name)
        self.auth = AuthService(self.fm)
        self.manager = RecruitmentManager(self.fm, auth_service=self.auth)
        self.admin = self.auth.dang_nhap("admin", "admin123")
        self.manager.them_vi_tri(JobPosition("PY", "Python Developer", "IT", 100, 200, 2, requirements="Python"))
        self.candidate = Candidate("C1", "Nguyễn An", "an@example.com", "0912345678", "PY", source="Giới thiệu")

    def tearDown(self):
        self.tmp.cleanup()

    def test_01_dang_nhap_va_bam_mat_khau(self):
        self.assertTrue(self.auth.lay_nguoi_dung().password_hash.startswith("pbkdf2_sha256$"))
        self.auth.dang_xuat()
        self.assertIsNone(self.auth.dang_nhap("admin", "wrong"))
        self.assertIsNotNone(self.auth.dang_nhap("admin", "admin123"))

    def test_02_crud_va_tim_uv(self):
        self.manager.them_uv(self.candidate)
        self.assertEqual(len(self.manager.tim_uv("nguyễn")), 1)
        self.candidate.full_name = "Nguyễn Bình"
        self.manager.sua_uv(self.candidate)
        self.assertEqual(self.manager.tim_uv_theo_ma("C1").full_name, "Nguyễn Bình")
        self.manager.xoa_uv("C1")
        self.assertEqual(self.manager.lay_ds_uv(), [])

    def test_03_email_va_sdt_khong_hop_le(self):
        with self.assertRaises(ValueError):
            Candidate("C2", "A", "bad@", "0912345678", "PY")
        with self.assertRaises(ValueError):
            Candidate("C2", "A", "a@example.com", "123", "PY")

    def test_04_trung_ma_va_thieu_vi_tri(self):
        self.manager.them_uv(self.candidate)
        with self.assertRaises(ValueError):
            self.manager.them_uv(self.candidate)
        with self.assertRaises(ValueError):
            self.manager.them_uv(Candidate("C2", "B", "b@example.com", "0987654321", "UNKNOWN"))

    def test_05_phan_quyen_nhan_vien(self):
        self.auth.dang_nhap("staff", "staff123")
        with self.assertRaises(PermissionError):
            self.manager.them_uv(self.candidate)
        with self.assertRaises(PermissionError):
            self.manager.them_vi_tri(JobPosition("QA", "QA", "IT", 1, 2, 1))

    def test_06_lich_su_va_ket_qua_pv(self):
        self.manager.them_uv(self.candidate)
        first = Interview("I1", "C1", 1, "2026-10-20 09:00", "Giảng viên")
        self.manager.luu_lich_pv(first)
        first.outcome, first.score = "Đạt", 80
        self.manager.luu_lich_pv(first)
        second = Interview("I2", "C1", 2, "2026-10-22 09:00", "Nhân sự", "Đạt", 90)
        self.manager.luu_lich_pv(second)
        self.assertEqual(len(self.manager.lay_lich_pv()), 2)
        self.assertEqual(self.manager.tim_uv_theo_ma("C1").status, Candidate.STATUS_DAT_OFFER)

    def test_07_vong_2_yeu_cau_dat_vong_1(self):
        self.manager.them_uv(self.candidate)
        with self.assertRaises(ValueError):
            self.manager.luu_lich_pv(Interview("I2", "C1", 2, "2026-10-22 09:00", "Nhân sự"))

    def test_08_trung_lich_pv(self):
        self.manager.them_uv(self.candidate)
        self.manager.them_uv(Candidate("C2", "B", "b@example.com", "0987654321", "PY"))
        self.manager.luu_lich_pv(Interview("I1", "C1", 1, "2026-10-20 09:00", "A"))
        with self.assertRaises(ValueError):
            self.manager.luu_lich_pv(Interview("I2", "C2", 1, "2026-10-20 09:00", "A"))

    def test_09_thong_ke_nguon_uv(self):
        self.manager.them_uv(self.candidate)
        self.manager.luu_lich_pv(Interview("I1", "C1", 1, "2026-10-20 09:00", "A", "Đạt", 80))
        self.manager.luu_lich_pv(Interview("I2", "C1", 2, "2026-10-21 09:00", "B", "Đạt", 90))
        self.assertEqual(self.manager.thong_ke_nguon()["Giới thiệu"]["rate"], 100.0)

    def test_10_tao_tai_khoan_va_doi_mat_khau(self):
        self.auth.tao_tai_khoan("U3", "Nhân viên Ba", "ba@example.com", "0987654321", "ba", "password123")
        self.auth.dang_nhap("ba", "password123")
        self.auth.doi_mat_khau("password123", "newpassword123")
        self.auth.dang_xuat()
        self.assertIsNone(self.auth.dang_nhap("ba", "password123"))
        self.assertIsNotNone(self.auth.dang_nhap("ba", "newpassword123"))

    def test_11_bao_loi_json_hong(self):
        self.fm.ghi_json("data/test.json", [{"a": 1}], backup=False)
        with open(os.path.join(self.tmp.name, "data", "test.json"), "w", encoding="utf8") as handle:
            handle.write("{broken")
        with self.assertRaises(JSONCorruptedError):
            self.fm.doc_json("data/test.json")

    def test_12_chuan_hoa_va_luu_tin_api(self):
        crawler = JobCrawler(self.fm)
        payload = json.dumps({"jobs": [{"id": 1, "title": "Python", "company_name": "Demo"}]}).encode()
        with patch("services.job_crawler.urlopen", return_value=io.BytesIO(payload)):
            ok, rows, message = crawler.lay_tin_it()
        self.assertTrue(ok)
        self.assertEqual(rows[0]["source"], crawler.API_URL)
        self.assertEqual(len(crawler.doc_tin()), 1)

    def test_13_xuat_csv(self):
        self.manager.them_uv(self.candidate)
        target = os.path.join(self.tmp.name, "report.csv")
        self.manager.xuat_csv(target)
        with open(target, "r", encoding="utf-8-sig") as handle:
            csv_data = handle.read()
        self.assertIn("Nguyễn An", csv_data)
        self.assertNotIn("Ngày vào làm", csv_data)

    def test_14_ngay_khong_hop_le(self):
        with self.assertRaises(ValueError):
            Interview("I1", "C1", 1, "2026-02-30 12:00", "A")

    def test_15_dem_pheu_tuyen_dung(self):
        self.manager.them_uv(self.candidate)
        self.manager.luu_lich_pv(Interview("I1", "C1", 1, "2026-10-20 09:00", "A", "Đạt", 80))
        self.manager.luu_lich_pv(Interview("I2", "C1", 2, "2026-10-21 09:00", "B", "Đạt", 90))
        self.assertEqual([count for _, count in self.manager.thong_ke_pheu()], [1, 1, 1, 1, 1])

    def test_16_nhan_vien_danh_gia_va_cap_nhat_ho_so(self):
        self.manager.them_uv(self.candidate)
        self.auth.dang_nhap("staff", "staff123")
        self.manager.luu_lich_pv(Interview("I1", "C1", 1, "2026-10-20 09:00", "A", "Đạt", 80))
        # Staff duoc cap nhat ho so (vd. doi ten) nhung khong duoc xoa
        self.candidate.full_name = "Nguyễn An Khang"
        self.manager.sua_uv(self.candidate)
        self.assertEqual(self.manager.tim_uv_theo_ma("C1").full_name, "Nguyễn An Khang")
        with self.assertRaises(PermissionError):
            self.manager.xoa_uv("C1")

    def test_17_khong_xoa_lich_su_pv(self):
        self.manager.them_uv(self.candidate)
        self.manager.luu_lich_pv(Interview("I1", "C1", 1, "2026-10-20 09:00", "A", "Đạt", 80))
        with self.assertRaises(ValueError):
            self.manager.xoa_lich_pv("I1")
        with self.assertRaises(ValueError):
            self.manager.xoa_uv("C1")

    def test_18_dat_offer_theo_chi_tieu(self):
        self.manager.sua_vi_tri(JobPosition("PY", "Python Developer", "IT", 100, 200, 1))
        self.manager.them_uv(self.candidate)
        self.manager.them_uv(Candidate("C2", "B", "b@example.com", "0987654321", "PY"))
        for candidate_id, suffix in [("C1", "1"), ("C2", "2")]:
            self.manager.luu_lich_pv(Interview("R1" + suffix, candidate_id, 1,
                f"2026-10-2{suffix} 09:00", "A", "Đạt", 80))
        self.manager.luu_lich_pv(Interview("R21", "C1", 2, "2026-10-23 09:00", "B", "Đạt", 90))
        with self.assertRaises(ValueError):
            self.manager.luu_lich_pv(Interview("R22", "C2", 2, "2026-10-24 09:00", "B", "Đạt", 90))

    def test_19_luu_ngay_theo_dd_mm_yyyy(self):
        interview = Interview("I1", "C1", 1, "2026-10-20 09:00", "Nhân sự")
        self.assertEqual(interview.starts_at, "20/10/2026 09:00")

    def test_20_chan_gt_so_am_va_khong_huu_han(self):
        for value in (-1, float("nan"), float("inf")):
            with self.subTest(value=value), self.assertRaises(ValueError):
                Candidate("C9", "Cửu", "cuu@example.com", "0912345678", "PY",
                          experience_years=value)
        with self.assertRaises(ValueError):
            JobPosition("BAD", "Bad", "IT", 0, float("inf"), 1)

    def test_21_bo_truong_join_date_cu(self):
        data = self.candidate.to_dict()
        data["join_date"] = "15/09/2026"
        loaded = Candidate.from_dict(data)
        self.assertNotIn("join_date", loaded.to_dict())

    def test_22_kt_va_chong_trung_cccd(self):
        # CCCD chuan VN hop le (001=Ha Noi, 0=Nam the ky 20, 98=1998)
        c1 = Candidate("C10", "Nguyễn An", "an10@example.com", "0912345678", "PY", cccd="001098012345")
        self.manager.them_uv(c1)
        self.assertEqual(len(self.manager.tim_uv("001098012345")), 1)

        # Trung CCCD -> bao loi
        c_dup = Candidate("C11", "Trần Bình", "binh11@example.com", "0987654321", "PY", cccd="001098012345")
        with self.assertRaises(ValueError):
            self.manager.them_uv(c_dup)

        # Sai do dai, chua chu, ma tinh sai, ma the ky sai, nam sinh tuong lai
        invalid_cccds = [
            "00109801234",
            "0010980123456",
            "00109801234a",
            "003098012345",
            "099098012345",
            "079598012345",
            "079299012345",
        ]
        for bad_cccd in invalid_cccds:
            with self.subTest(cccd=bad_cccd), self.assertRaises(ValueError):
                Candidate("C12", "Test", "t@example.com", "0912345678", "PY", cccd=bad_cccd)

    def test_23_chan_dat_offer_vuot_chi_tieu_khi_them_sua(self):
        # Vi tri PY co chi tieu 2 (xem setUp)
        for ma, email, sdt in [("C20", "c20@example.com", "0912345601"), ("C21", "c21@example.com", "0912345602")]:
            ung_vien = Candidate(ma, "Ứng viên " + ma, email, sdt, "PY", status=Candidate.STATUS_DAT_OFFER)
            self.manager.them_uv(ung_vien)
        # Nguoi thu 3 them thang o trang thai Dat/Offer -> bi chan
        thu_ba = Candidate("C22", "Ứng viên C22", "c22@example.com", "0912345603", "PY",
                           status=Candidate.STATUS_DAT_OFFER)
        with self.assertRaises(ValueError):
            self.manager.them_uv(thu_ba)
        # Them o trang thai Nop ho so roi sua sang Dat/Offer -> cung bi chan
        thu_ba.status = Candidate.STATUS_NOP_HO_SO
        self.manager.them_uv(thu_ba)
        thu_ba.status = Candidate.STATUS_DAT_OFFER
        with self.assertRaises(ValueError):
            self.manager.sua_uv(thu_ba)
        # Nguoi da Dat/Offer sua thong tin khac van duoc
        da_offer = self.manager.tim_uv_theo_ma("C20")
        da_offer.full_name = "Ứng viên C20 đã sửa"
        self.manager.sua_uv(da_offer)

    def test_24_nhan_vien_khong_duoc_them_ung_vien(self):
        self.auth.dang_nhap("staff", "staff123")
        with self.assertRaises(PermissionError):
            self.manager.them_uv(self.candidate)


if __name__ == "__main__":
    unittest.main()
