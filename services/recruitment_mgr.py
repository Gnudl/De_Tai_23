import csv
import os

from models.candidate import Candidate
from models.job_position import JobPosition
from models.interview import Interview
from services.file_manager import FileManager


class RecruitmentManager:
    """Quan ly CRUD, lich phong van, phan quyen va thong ke tu du lieu JSON."""

    DEFAULT_CANDIDATES_FILE = "data/candidates.json"
    DEFAULT_JOBS_FILE = "data/jobs.json"
    DEFAULT_INTERVIEWS_FILE = "data/interviews.json"

    CSV_HEADERS = [
        "ID",
        "Họ tên",
        "Email",
        "Số điện thoại",
        "CCCD",
        "Vị trí",
        "Kinh nghiệm",
        "Trạng thái",
        "Điểm",
        "Nguồn ứng viên",
    ]

    def __init__(
        self,
        file_manager=None,
        candidates_file=None,
        jobs_file=None,
        interviews_file=None,
        auth_service=None,
    ):
        self.file_manager = file_manager or FileManager()
        self.candidates_file = candidates_file or self.DEFAULT_CANDIDATES_FILE
        self.jobs_file = jobs_file or self.DEFAULT_JOBS_FILE
        self.interviews_file = interviews_file or self.DEFAULT_INTERVIEWS_FILE
        self.auth_service = auth_service

    def _can_admin(self):
        if self.auth_service is not None and not self.auth_service.la_admin():
            raise PermissionError("Chức năng này chỉ dành cho Quản trị viên.")

    def _can_dang_nhap(self):
        if self.auth_service is not None and not self.auth_service.da_dang_nhap():
            raise PermissionError("Vui lòng đăng nhập.")

    def _kt_chi_tieu(self, candidate):
        """Khong cho so ung vien Dat/Offer vuot chi tieu cua vi tri."""
        if candidate.status != Candidate.STATUS_DAT_OFFER:
            return
        job = self.tim_vi_tri(candidate.position_id)
        if job is None:
            return
        da_offer = 0
        for c in self.lay_ds_uv():
            cung_vi_tri = c.position_id == candidate.position_id
            khac_nguoi = c.person_id != candidate.person_id
            if cung_vi_tri and khac_nguoi and c.status == Candidate.STATUS_DAT_OFFER:
                da_offer += 1
        if da_offer >= job.quota:
            raise ValueError("Vị trí đã đủ chỉ tiêu tuyển dụng.")

    def _doc_ds(self, filename):
        rows = self.file_manager.doc_json(filename, default=[])
        if not isinstance(rows, list):
            raise ValueError(f"Dữ liệu trong {filename} phải là danh sách JSON.")
        return rows

    # Quan ly ung vien

    def lay_ds_uv(self):
        """Lay toan bo danh sach ung vien tu file JSON."""
        raw_list = self._doc_ds(self.candidates_file)
        candidates = []
        for item in raw_list:
            try:
                candidates.append(Candidate.from_dict(item))
            except (TypeError, ValueError, AttributeError) as exc:
                raise ValueError(f"Hồ sơ ứng viên số {len(candidates) + 1} bị lỗi: {exc}") from exc
        return candidates

    def _luu_ds_uv(self, candidates):
        """Luu danh sach ung vien vao file JSON an toan."""
        data = [c.to_dict() for c in candidates]
        self.file_manager.ghi_json(self.candidates_file, data, backup=True)

    def tim_uv_theo_ma(self, candidate_id):
        """Tim kiem ung vien theo ma ID."""
        if not candidate_id:
            return None
        clean_id = str(candidate_id).strip().lower()
        for c in self.lay_ds_uv():
            if c.person_id.lower() == clean_id:
                return c
        return None

    def them_uv(self, candidate):
        """Them moi mot ung vien."""
        if not isinstance(candidate, Candidate):
            raise TypeError("Dữ liệu phải là một đối tượng Candidate.")
        self._can_admin()
        job = self.tim_vi_tri(candidate.position_id)
        if job is None or job.status != JobPosition.STATUS_DANG_TUYEN:
            raise ValueError("Vị trí ứng tuyển không tồn tại hoặc không còn tuyển.")
        self._kt_chi_tieu(candidate)

        candidates = self.lay_ds_uv()
        # Kiem tra trung ID va trung CCCD
        for existing in candidates:
            if existing.person_id.lower() == candidate.person_id.lower():
                raise ValueError(f"Mã ứng viên '{candidate.person_id}' đã tồn tại trong hệ thống. Không thể thêm trùng.")
            if candidate.cccd and existing.cccd == candidate.cccd:
                raise ValueError(f"Số CCCD '{candidate.cccd}' đã tồn tại ở ứng viên [{existing.person_id}].")

        candidates.append(candidate)
        self._luu_ds_uv(candidates)
        return candidate

    def sua_uv(self, candidate):
        """Cap nhat thong tin ung vien da co trong he thong."""
        if not isinstance(candidate, Candidate):
            raise TypeError("Dữ liệu phải là một đối tượng Candidate.")
        # Staff cung duoc cap nhat ho so (vd. sang loc CV), chi Admin moi them/xoa
        self._can_dang_nhap()
        job = self.tim_vi_tri(candidate.position_id)
        if job is None:
            raise ValueError("Vị trí ứng tuyển không tồn tại.")
        self._kt_chi_tieu(candidate)

        candidates = self.lay_ds_uv()
        if candidate.cccd:
            for existing in candidates:
                if existing.person_id.lower() != candidate.person_id.lower() and existing.cccd == candidate.cccd:
                    raise ValueError(f"Số CCCD '{candidate.cccd}' đã tồn tại ở ứng viên [{existing.person_id}].")
        found = False
        for i, existing in enumerate(candidates):
            if existing.person_id.lower() == candidate.person_id.lower():
                if existing.position_id != candidate.position_id and any(
                    row.candidate_id == candidate.person_id for row in self.lay_lich_pv()
                ):
                    raise ValueError("Không đổi vị trí của ứng viên đã có lịch phỏng vấn.")
                candidates[i] = candidate
                found = True
                break

        if not found:
            raise ValueError(f"Không tìm thấy ứng viên có mã '{candidate.person_id}' để cập nhật.")

        self._luu_ds_uv(candidates)
        return candidate

    def xoa_uv(self, candidate_id, current_user=None):
        """Xoa ung vien khoi he thong."""
        self._can_admin()
        if current_user is not None:
            if not current_user.la_admin():
                raise PermissionError("Nhân viên (Staff) không có quyền xóa ứng viên. Chỉ Quản trị viên (Admin) mới có quyền này.")
        if any(i.candidate_id.casefold() == str(candidate_id).strip().casefold() for i in self.lay_lich_pv()):
            raise ValueError("Không thể xóa ứng viên đã có lịch phỏng vấn; cần giữ lịch sử.")

        candidates = self.lay_ds_uv()
        initial_count = len(candidates)
        candidates = [c for c in candidates if c.person_id.lower() != str(candidate_id).strip().lower()]

        if len(candidates) == initial_count:
            raise ValueError(f"Không tìm thấy ứng viên có mã '{candidate_id}' để xóa.")

        self._luu_ds_uv(candidates)
        return True

    def tim_uv(self, keyword, candidates=None):
        """Tim kiem ung vien theo ho ten, so dien thoai hoac CCCD."""
        source = candidates if candidates is not None else self.lay_ds_uv()
        if not keyword or not str(keyword).strip():
            return source

        term = str(keyword).strip().lower()
        results = []
        for c in source:
            # Khop ten, so dien thoai hoac so CCCD
            if term in c.full_name.lower() or term in c.phone or term in c.cccd:
                results.append(c)
        return results

    def loc_uv(self, position_id=None, status=None, candidates=None):
        """Loc ung vien ket hop theo vi tri tuyen dung va trang thai."""
        source = candidates if candidates is not None else self.lay_ds_uv()
        results = source

        if position_id and str(position_id).strip() and str(position_id).strip() != "Tất cả":
            pos = str(position_id).strip().lower()
            results = [c for c in results if c.position_id.lower() == pos]

        if status and str(status).strip() and str(status).strip() != "Tất cả":
            stat = str(status).strip().lower()
            results = [c for c in results if c.status.lower() == stat]

        return results

    def truy_van_uv(self, keyword=None, position_id=None, status=None):
        """Tim kiem va loc ket hop tren danh sach ung vien."""
        results = self.lay_ds_uv()
        if keyword:
            results = self.tim_uv(keyword, results)
        if position_id or status:
            results = self.loc_uv(position_id, status, results)
        return results

    # Quan ly vi tri tuyen dung

    def lay_ds_vi_tri(self):
        """Lay toan bo danh sach vi tri tuyen dung."""
        raw_list = self._doc_ds(self.jobs_file)
        jobs = []
        for item in raw_list:
            try:
                jobs.append(JobPosition.from_dict(item))
            except (TypeError, ValueError, AttributeError) as exc:
                raise ValueError(f"Vị trí tuyển dụng số {len(jobs) + 1} bị lỗi: {exc}") from exc
        return jobs

    def _luu_ds_vi_tri(self, jobs):
        """Luu danh sach vi tri tuyen dung an toan."""
        data = [j.to_dict() for j in jobs]
        self.file_manager.ghi_json(self.jobs_file, data, backup=True)

    def tim_vi_tri(self, position_id):
        """Tim vi tri tuyen dung theo ma position_id."""
        if not position_id:
            return None
        clean_id = str(position_id).strip().lower()
        for j in self.lay_ds_vi_tri():
            if j.position_id.lower() == clean_id:
                return j
        return None

    def them_vi_tri(self, job):
        """Them moi vi tri tuyen dung (kiem tra trung ma)."""
        if not isinstance(job, JobPosition):
            raise TypeError("Dữ liệu phải là một đối tượng JobPosition.")
        self._can_admin()

        jobs = self.lay_ds_vi_tri()
        for existing in jobs:
            if existing.position_id.lower() == job.position_id.lower():
                raise ValueError(f"Mã vị trí tuyển dụng '{job.position_id}' đã tồn tại trong hệ thống.")

        jobs.append(job)
        self._luu_ds_vi_tri(jobs)
        return job

    def sua_vi_tri(self, job):
        """Cap nhat thong tin vi tri tuyen dung."""
        if not isinstance(job, JobPosition):
            raise TypeError("Dữ liệu phải là một đối tượng JobPosition.")
        self._can_admin()

        jobs = self.lay_ds_vi_tri()
        found = False
        for i, existing in enumerate(jobs):
            if existing.position_id.lower() == job.position_id.lower():
                jobs[i] = job
                found = True
                break

        if not found:
            raise ValueError(f"Không tìm thấy vị trí tuyển dụng có mã '{job.position_id}' để cập nhật.")

        self._luu_ds_vi_tri(jobs)
        return job

    def xoa_vi_tri(self, position_id, current_user=None):
        """Xoa vi tri tuyen dung."""
        self._can_admin()
        if current_user is not None and not current_user.la_admin():
            raise PermissionError("Chỉ Quản trị viên (Admin) mới có quyền xóa vị trí tuyển dụng.")

        clean_id = str(position_id).strip().lower()

        # Kiem tra rang buoc tham chieu ung vien
        for c in self.lay_ds_uv():
            if c.position_id.lower() == clean_id:
                raise ValueError(
                    f"Không thể xóa vị trí '{position_id}' vì hiện đang có ứng viên [{c.person_id} - {c.full_name}] ứng tuyển."
                )

        jobs = self.lay_ds_vi_tri()
        initial_count = len(jobs)
        jobs = [j for j in jobs if j.position_id.lower() != clean_id]

        if len(jobs) == initial_count:
            raise ValueError(f"Không tìm thấy vị trí tuyển dụng có mã '{position_id}' để xóa.")

        self._luu_ds_vi_tri(jobs)
        return True

    # Lich phong van va thong ke

    def lay_lich_pv(self):
        result = []
        for index, row in enumerate(self._doc_ds(self.interviews_file), 1):
            try:
                result.append(Interview.from_dict(row))
            except (TypeError, ValueError) as exc:
                raise ValueError(f"Lịch phỏng vấn số {index} bị lỗi: {exc}") from exc
        return result

    def luu_lich_pv(self, interview):
        self._can_dang_nhap()
        if self.tim_uv_theo_ma(interview.candidate_id) is None:
            raise ValueError("Ứng viên không tồn tại.")
        rows = self.lay_lich_pv()
        if interview.round_number == 1 and any(x.candidate_id == interview.candidate_id and x.round_number == 2 for x in rows):
            previous = next((x for x in rows if x.candidate_id == interview.candidate_id and x.round_number == 1), None)
            if previous and (interview.outcome != previous.outcome or interview.score != previous.score):
                raise ValueError("Không đổi kết quả vòng 1 sau khi đã có lịch vòng 2.")
        for existing in rows:
            if existing.interview_id != interview.interview_id and existing.candidate_id == interview.candidate_id and existing.round_number == interview.round_number:
                raise ValueError("Ứng viên đã có lịch cho vòng này.")
            if existing.interview_id != interview.interview_id and existing.candidate_id == interview.candidate_id and existing.starts_at == interview.starts_at:
                raise ValueError("Ứng viên đã có lịch vào thời điểm này.")
            if existing.interview_id != interview.interview_id and existing.interviewer.casefold() == interview.interviewer.casefold() and existing.starts_at == interview.starts_at:
                raise ValueError("Người phỏng vấn đã có lịch vào thời điểm này.")
        if interview.round_number == 2 and interview.outcome == "Đạt":
            candidate = self.tim_uv_theo_ma(interview.candidate_id)
            job = self.tim_vi_tri(candidate.position_id)
            already_offered = sum(c.position_id == candidate.position_id and c.status == Candidate.STATUS_DAT_OFFER
                                  and c.person_id != candidate.person_id for c in self.lay_ds_uv())
            if already_offered >= job.quota:
                raise ValueError("Vị trí đã đủ chỉ tiêu tuyển dụng.")
        for index, existing in enumerate(rows):
            if existing.interview_id == interview.interview_id:
                if existing.candidate_id != interview.candidate_id or existing.round_number != interview.round_number:
                    raise ValueError("Không đổi ứng viên hoặc vòng của lịch đã tạo.")
                if existing.outcome != "Chờ đánh giá" and interview.outcome == "Chờ đánh giá":
                    raise ValueError("Không thể xóa kết quả đã đánh giá.")
                rows[index] = interview
                break
        else:
            if interview.round_number == 2:
                previous = next((x for x in rows if x.candidate_id == interview.candidate_id and x.round_number == 1), None)
                if previous is None or previous.outcome != "Đạt":
                    raise ValueError("Chỉ lập vòng 2 sau khi vòng 1 đạt.")
            rows.append(interview)
        self.file_manager.ghi_json(self.interviews_file, [x.to_dict() for x in rows], backup=True)
        self._dong_bo_tt_uv(interview.candidate_id)
        return interview

    def xoa_lich_pv(self, interview_id):
        self._can_admin()
        rows = self.lay_lich_pv()
        target = next((x for x in rows if x.interview_id == interview_id), None)
        if target is None:
            raise ValueError("Không tìm thấy lịch phỏng vấn.")
        if target.outcome != "Chờ đánh giá":
            raise ValueError("Không thể xóa lịch đã có kết quả; hãy giữ lịch sử đánh giá.")
        self.file_manager.ghi_json(self.interviews_file, [x.to_dict() for x in rows if x.interview_id != interview_id], backup=True)
        self._dong_bo_tt_uv(target.candidate_id)

    def _dong_bo_tt_uv(self, candidate_id):
        candidate = self.tim_uv_theo_ma(candidate_id)
        records = {x.round_number: x for x in self.lay_lich_pv() if x.candidate_id == candidate_id}
        if not records:
            candidate.status = Candidate.STATUS_NOP_HO_SO
            candidate.interview_score = 0
        else:
            latest = records.get(2) or records.get(1)
            if latest.outcome == "Không đạt":
                candidate.status = Candidate.STATUS_LOAI
            elif latest.round_number == 2 and latest.outcome == "Đạt":
                candidate.status = Candidate.STATUS_DAT_OFFER
            elif latest.round_number == 2:
                candidate.status = Candidate.STATUS_PV_VONG_2
            else:
                candidate.status = Candidate.STATUS_PV_VONG_1
            candidate.interview_score = latest.score or 0
        # Ghi truc tiep vi nhan vien duoc phep danh gia nhung khong sua ho so goc
        candidates = self.lay_ds_uv()
        for index, item in enumerate(candidates):
            if item.person_id == candidate_id:
                candidates[index] = candidate
        self._luu_ds_uv(candidates)

    def thong_ke_nguon(self):
        candidates = self.lay_ds_uv()
        sources = {}
        for candidate in candidates:
            item = sources.setdefault(candidate.source, {"total": 0, "passed": 0})
            item["total"] += 1
            if candidate.status == Candidate.STATUS_DAT_OFFER:
                item["passed"] += 1
        return {name: {**item, "rate": round(item["passed"] * 100 / item["total"], 1)} for name, item in sources.items()}

    def thong_ke_pheu(self):
        """Dem so ho so tung di den moi moc; du lieu moi dung lich phong van."""
        candidates = self.lay_ds_uv()
        interviews = self.lay_lich_pv()
        round_one = {x.candidate_id for x in interviews if x.round_number == 1}
        round_two = {x.candidate_id for x in interviews if x.round_number == 2}
        screened = sum(c.status != Candidate.STATUS_NOP_HO_SO for c in candidates)
        reached_one = sum(c.person_id in round_one or c.status in (
            Candidate.STATUS_PV_VONG_1, Candidate.STATUS_PV_VONG_2, Candidate.STATUS_DAT_OFFER
        ) for c in candidates)
        reached_two = sum(c.person_id in round_two or c.status in (
            Candidate.STATUS_PV_VONG_2, Candidate.STATUS_DAT_OFFER
        ) for c in candidates)
        offers = sum(c.status == Candidate.STATUS_DAT_OFFER for c in candidates)
        return [("Nộp hồ sơ", len(candidates)), ("Đã duyệt CV", screened),
                ("Đến vòng 1", reached_one), ("Đến vòng 2", reached_two),
                ("Đạt/Offer", offers)]

    # Xuat CSV

    def xuat_csv(self, filepath, candidates=None):
        """Xuat danh sach ung vien ra file CSV."""
        source = candidates if candidates is not None else self.lay_ds_uv()
        abs_path = self.file_manager.lay_duong_dan(filepath)
        os.makedirs(os.path.dirname(abs_path), exist_ok=True)

        with open(abs_path, "w", newline="", encoding="utf-8-sig") as csvfile:
            writer = csv.writer(csvfile)
            writer.writerow(self.CSV_HEADERS)

            for c in source:
                writer.writerow([
                    c.person_id,
                    c.full_name,
                    c.email,
                    c.phone,
                    c.cccd,
                    c.position_id,
                    c.experience_years,
                    c.status,
                    c.interview_score,
                    c.source,
                ])

        return abs_path
