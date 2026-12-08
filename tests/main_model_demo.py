from pathlib import Path
from pprint import pprint
import sys

# File chay thu duoc dat trong thu muc tests
project_dir = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(project_dir))

from models.candidate import Candidate
from models.interview import Interview
from models.job_position import JobPosition
from models.user import User
from services.auth_service import AuthService


def in_dict(ten, doi_tuong):
    # In dictionary tu to_dict(); cat ngan chuoi hash cho de nhin
    data = doi_tuong.to_dict()
    if "password_hash" in data:
        data["password_hash"] = data["password_hash"][:28] + "..."
    print("\n" + ten)
    pprint(data, width=76, sort_dicts=False)


def chay_demo():
    print("=== Khoi tao cac lop du lieu va in to_dict() ===")

    candidate = Candidate(
        "C01", "Nguyễn Văn An", "an.nguyen@example.com", "0901234567",
        "PY", experience_years=2, source="LinkedIn", cccd="001098012345",
    )
    in_dict("1. Candidate (co truong cccd)", candidate)

    user = User(
        "U01", "Quản trị viên", "admin@example.com", "0912345678",
        "admin", AuthService.bam_mat_khau("Admin@123"), User.ROLE_ADMIN,
    )
    in_dict("2. User", user)

    job = JobPosition("PY", "Python Developer", "IT", 10000000, 15000000, 2)
    in_dict("3. JobPosition", job)

    interview = Interview("I01", "C01", 1, "20/10/2026 09:00", "Trần Thị Bình")
    in_dict("4. Interview (starts_at dang dd/MM/YYYY HH:MM)", interview)

    print("\n=== from_dict() dung lai du lieu tu to_dict() ===")
    lai = Candidate.from_dict(candidate.to_dict())
    print("Candidate:", lai.person_id, lai.full_name, "| cccd =", lai.cccd)

    print("\n=== Du lieu sai bi tu choi ===")
    try:
        Candidate("C02", "Lê Văn Cường", "cuong@example.com", "0907654321",
                  "PY", cccd="123")
    except ValueError as error:
        print("Loi cccd:", error)
    try:
        Interview("I02", "C01", 1, "2026-13-45 99:99", "Trần Thị Bình")
    except ValueError as error:
        print("Loi ngay gio:", error)


if __name__ == "__main__":
    chay_demo()
