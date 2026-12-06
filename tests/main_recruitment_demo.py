from pathlib import Path
import sys

# Lay thu muc goc cua du an tu vi tri file trong tests
project_dir = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(project_dir))

from tempfile import TemporaryDirectory

from models.candidate import Candidate
from models.job_position import JobPosition
from services.file_manager import FileManager
from services.recruitment_mgr import RecruitmentManager


def hien_uv(candidates):
    for candidate in candidates:
        print(candidate.person_id, candidate.full_name,
              candidate.position_id, candidate.phone, sep=" | ")
    print("Số ứng viên:", len(candidates))


def chay_demo():
    # Dung thu muc tam de khong thay doi du lieu cua nhom
    with TemporaryDirectory(dir=project_dir) as folder:
        file_manager = FileManager(folder)
        manager = RecruitmentManager(file_manager)

        manager.them_vi_tri(
            JobPosition("PY", "Python Developer", "IT", 10000000, 15000000, 2)
        )
        manager.them_vi_tri(
            JobPosition("HR", "Nhân viên tuyển dụng", "HR", 8000000, 12000000, 1)
        )

        print("1. Thêm ứng viên")
        candidate = Candidate("C01", "Nguyễn Văn An",
                              "an@example.com", "0912345678", "PY")
        manager.them_uv(candidate)
        manager.them_uv(
            Candidate("C02", "Trần Thị Bình",
                      "binh@example.com", "0987654321", "HR")
        )
        hien_uv(manager.lay_ds_uv())

        print("\n2. Tìm tên có chữ Nguyễn")
        hien_uv(manager.tim_uv("nguyễn"))

        print("\n3. Lọc ứng viên theo vị trí PY")
        hien_uv(manager.loc_uv(position_id="PY"))

        print("\n4. Cập nhật số điện thoại C01")
        candidate.phone = "0901234567"
        manager.sua_uv(candidate)
        result = manager.tim_uv_theo_ma("C01")
        print(result.person_id, result.full_name, result.phone, sep=" | ")

        print("\n5. Thêm trùng mã C01")
        try:
            manager.them_uv(candidate)
        except ValueError as error:
            print("Lỗi:", error)
        print("Số ứng viên sau khi thử:", len(manager.lay_ds_uv()))

        print("\n6. Thêm ứng viên vào vị trí NONE")
        try:
            manager.them_uv(
                Candidate("C03", "Lê Văn Cường",
                          "cuong@example.com", "0934567890", "NONE")
            )
        except ValueError as error:
            print("Lỗi:", error)
        print("Số ứng viên sau khi thử:", len(manager.lay_ds_uv()))

        print("\n7. Xóa ứng viên C02")
        print("Kết quả xóa:", manager.xoa_uv("C02"))
        hien_uv(manager.lay_ds_uv())


if __name__ == "__main__":
    chay_demo()
