from datetime import datetime
import math
import re

from models.person import Person

# Regex 12 chữ số cho số Căn cước công dân Việt Nam
CCCD_REGEX = re.compile(r"^\d{12}$")

# 63 mã tỉnh/thành phố hợp lệ theo chuẩn CCCD Việt Nam (001 - 096)
VALID_PROVINCE_CODES = {
    "001", "002", "004", "006", "008", "010", "011", "012", "014", "015",
    "017", "019", "020", "022", "024", "025", "026", "027", "030", "031",
    "033", "034", "035", "036", "037", "038", "040", "042", "044", "045",
    "046", "048", "049", "051", "052", "054", "056", "058", "060", "062",
    "064", "066", "067", "068", "070", "072", "074", "075", "077", "079",
    "080", "082", "083", "084", "086", "087", "089", "091", "092", "093",
    "094", "095", "096",
}


class Candidate(Person):
    """Lớp Candidate đại diện cho hồ sơ ứng viên tuyển dụng."""

    # Danh mục các vòng/trạng thái tuyển dụng chuẩn
    STATUS_NOP_HO_SO = "Nộp hồ sơ"
    STATUS_DUYET_CV = "Duyệt CV"
    STATUS_PV_VONG_1 = "Phỏng vấn vòng 1"
    STATUS_PV_VONG_2 = "Phỏng vấn vòng 2"
    STATUS_DAT_OFFER = "Đạt/Offer"
    STATUS_LOAI = "Loại"

    VALID_STATUSES = [
        STATUS_NOP_HO_SO,
        STATUS_DUYET_CV,
        STATUS_PV_VONG_1,
        STATUS_PV_VONG_2,
        STATUS_DAT_OFFER,
        STATUS_LOAI,
    ]

    def __init__(
        self,
        person_id,
        full_name,
        email,
        phone,
        position_id,
        experience_years = 0.0,
        status = STATUS_NOP_HO_SO,
        interview_score = 0.0,
        source = "Khác",
        cccd = "",
    ):
        # Gọi hàm khởi tạo của lớp cha Person
        super().__init__(person_id, full_name, email, phone)

        self._position_id = ""
        self._experience_years = 0.0
        self._status = self.STATUS_NOP_HO_SO
        self._interview_score = 0.0
        self._source = ""
        self._cccd = ""

        # Gán qua setter để kiểm tra ràng buộc nghiệp vụ
        self.position_id = position_id
        self.experience_years = experience_years
        self.status = status
        self.interview_score = interview_score
        self.source = source
        self.cccd = cccd

    @property
    def cccd(self):
        return self._cccd

    @cccd.setter
    def cccd(self, value):
        val = str(value).strip() if value is not None else ""
        if not val:
            self._cccd = ""
            return
        if not CCCD_REGEX.match(val):
            raise ValueError(
                f"Số CCCD không hợp lệ: '{value}'. CCCD Việt Nam phải gồm đúng 12 chữ số."
            )
        province_code = val[:3]
        if province_code not in VALID_PROVINCE_CODES:
            raise ValueError(
                f"Mã tỉnh/thành trong CCCD không hợp lệ: '{province_code}'."
            )
        century_gender = val[3]
        if century_gender not in ("0", "1", "2", "3"):
            raise ValueError(
                f"Mã thế kỷ/giới tính (chữ số thứ 4) trong CCCD không hợp lệ: '{century_gender}'."
            )
        birth_year = (1900 if century_gender in ("0", "1") else 2000) + int(val[4:6])
        current_year = datetime.now().year
        if birth_year > current_year:
            raise ValueError(
                f"Năm sinh ({birth_year}) trong số CCCD không được lớn hơn năm hiện tại ({current_year})."
            )
        self._cccd = val

    @property
    def source(self):
        return self._source

    @source.setter
    def source(self, value):
        if not isinstance(value, str) or not value.strip():
            raise ValueError("Nguồn ứng viên không được để trống.")
        self._source = value.strip()

    @property
    def position_id(self):
        return self._position_id

    @position_id.setter
    def position_id(self, value):
        if not value or not str(value).strip():
            raise ValueError("Mã vị trí ứng tuyển không được để trống.")
        self._position_id = str(value).strip()

    @property
    def experience_years(self):
        return self._experience_years

    @experience_years.setter
    def experience_years(self, value):
        try:
            val = float(value)
        except (ValueError, TypeError):
            raise ValueError("Số năm kinh nghiệm phải là số.")
        if not math.isfinite(val) or val < 0:
            raise ValueError("Số năm kinh nghiệm phải là số hữu hạn và không âm.")
        self._experience_years = val

    @property
    def status(self):
        return self._status

    @status.setter
    def status(self, value):
        val = str(value).strip() if value else ""
        if val not in self.VALID_STATUSES:
            raise ValueError(
                f"Trạng thái '{value}' không hợp lệ. Phải là một trong: {', '.join(self.VALID_STATUSES)}"
            )
        self._status = val

    @property
    def interview_score(self):
        return self._interview_score

    @interview_score.setter
    def interview_score(self, value):
        try:
            val = float(value)
        except (ValueError, TypeError):
            raise ValueError("Điểm phỏng vấn phải là một số.")
        if not math.isfinite(val) or not (0.0 <= val <= 100.0):
            raise ValueError(f"Điểm phỏng vấn phải nằm trong khoảng từ 0 đến 100 (nhận được: {value}).")
        self._interview_score = val

    def to_dict(self):
        """Tuần tự hóa đối tượng Candidate thành dictionary."""
        return {
            "person_id": self._person_id,
            "full_name": self._full_name,
            "email": self._email,
            "phone": self._phone,
            "cccd": self._cccd,
            "position_id": self._position_id,
            "experience_years": self._experience_years,
            "status": self._status,
            "interview_score": self._interview_score,
            "source": self._source,
        }

    def get_role_display(self):
        """Hiển thị vai trò của Candidate."""
        return "Ứng viên"

    def __str__(self):
        return (
            f"Ứng viên [{self._person_id}] {self._full_name} | Vị trí: {self._position_id} | "
            f"Trạng thái: {self._status} | Điểm: {self._interview_score} | KN: {self._experience_years} năm"
        )

    @classmethod
    def from_dict(cls, data):
        """Khởi tạo đối tượng Candidate từ dictionary."""
        return cls(
            person_id=data.get("person_id", ""),
            full_name=data.get("full_name", ""),
            email=data.get("email", ""),
            phone=data.get("phone", ""),
            position_id=data.get("position_id", ""),
            experience_years=data.get("experience_years", 0.0),
            status=data.get("status", cls.STATUS_NOP_HO_SO),
            interview_score=data.get("interview_score", 0.0),
            source=data.get("source", "Khác"),
            cccd=data.get("cccd", ""),
        )
