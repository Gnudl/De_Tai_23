import hashlib
import hmac
import secrets

from models.user import User
from services.file_manager import FileManager


class AuthService:
    """Dich vu xac thuc va phan quyen nguoi dung."""

    DEFAULT_USERS_FILE = "data/users.json"

    def __init__(self, file_manager=None, users_file=None):
        self.file_manager = file_manager or FileManager()
        self.users_file = users_file or self.DEFAULT_USERS_FILE
        self._current_user = None

        # Tu dong nap hoac khoi tao tai khoan ban dau
        self._tao_tk_mac_dinh()

    @staticmethod
    def bam_mat_khau(password):
        """Bam mat khau PBKDF2 voi salt rieng cho tung tai khoan."""
        if not password:
            return ""
        salt = secrets.token_hex(16)
        digest = hashlib.pbkdf2_hmac("sha256", password.encode("utf-8"), bytes.fromhex(salt), 200_000)
        return f"pbkdf2_sha256$200000${salt}${digest.hex()}"

    @staticmethod
    def kt_mat_khau(password, hashed):
        """Kiem tra mat khau voi gia tri bam da luu."""
        if not password or not hashed:
            return False
        if hashed.startswith("pbkdf2_sha256$"):
            try:
                _, rounds, salt, digest = hashed.split("$")
                actual = hashlib.pbkdf2_hmac("sha256", password.encode("utf-8"), bytes.fromhex(salt), int(rounds))
                return hmac.compare_digest(actual, bytes.fromhex(digest))
            except (ValueError, TypeError):
                return False
        # Tuong thich tai khoan mau da luu tu phien ban cu
        return hmac.compare_digest(hashlib.sha256(password.encode("utf-8")).hexdigest(), hashed)

    def _doc_tai_khoan(self):
        """Doc danh sach nguoi dung tu users.json."""
        raw_data = self.file_manager.doc_json(self.users_file, default=[])
        users = []
        if not isinstance(raw_data, list):
            raise ValueError("users.json phải chứa một danh sách tài khoản.")
        for item in raw_data:
            try:
                users.append(User.from_dict(item))
            except (TypeError, ValueError, AttributeError) as exc:
                raise ValueError(f"Tài khoản số {len(users) + 1} bị lỗi: {exc}") from exc
        return users

    def _luu_tai_khoan(self, users):
        """Ghi danh sach nguoi dung vao users.json mot cach an toan."""
        data = [u.to_dict() for u in users]
        self.file_manager.ghi_json(self.users_file, data, backup=True)

    def _tao_tk_mac_dinh(self):
        """Khoi tao tai khoan mau neu users.json chua co nguoi dung."""
        users = self._doc_tai_khoan()
        if not users:
            # Tao tai khoan mau voi mat khau da bam
            default_admin = User(
                person_id="U01",
                full_name="Quản trị viên Hệ thống",
                email="admin@recruitment.vn",
                phone="0901234567",
                username="admin",
                password_hash=self.bam_mat_khau("admin123"),
                role=User.ROLE_ADMIN,
            )
            default_staff = User(
                person_id="U02",
                full_name="Nhân viên Tuyển dụng",
                email="staff@recruitment.vn",
                phone="0987654321",
                username="staff",
                password_hash=self.bam_mat_khau("staff123"),
                role=User.ROLE_STAFF,
            )
            self._luu_tai_khoan([default_admin, default_staff])

    def dang_nhap(self, username, password):
        """Dang nhap nguoi dung bang username va password."""
        if not username or not password:
            return None

        clean_username = username.strip()
        users = self._doc_tai_khoan()

        for user in users:
            if user.username.lower() == clean_username.lower():
                if self.kt_mat_khau(password, user.password_hash):
                    self._current_user = user
                    if not user.password_hash.startswith("pbkdf2_sha256$"):
                        user.password_hash = self.bam_mat_khau(password)
                        self._luu_tai_khoan(users)
                    return user
        return None

    def dang_xuat(self):
        """Dang xuat nguoi dung hien tai."""
        self._current_user = None

    def lay_nguoi_dung(self):
        """Lay thong tin nguoi dung dang dang nhap."""
        return self._current_user

    def da_dang_nhap(self):
        """Kiem tra co nguoi dung nao dang dang nhap khong."""
        return self._current_user is not None

    def co_vai_tro(self, role):
        """Kiem tra nguoi dung hien tai co vai tro tuong ung khong."""
        if not self._current_user:
            return False
        return self._current_user.role == role

    def la_admin(self):
        """Kiem tra nguoi dung hien tai co quyen Admin khong."""
        return self.co_vai_tro(User.ROLE_ADMIN)

    def la_nhan_vien(self):
        """Kiem tra nguoi dung hien tai co quyen Staff khong."""
        return self.co_vai_tro(User.ROLE_STAFF)

    def tao_tai_khoan(self, person_id, full_name, email, phone,
                      username, password, role=User.ROLE_STAFF):
        if not self.la_admin():
            raise PermissionError("Chỉ Quản trị viên được tạo tài khoản.")
        if len(password) < 8:
            raise ValueError("Mật khẩu phải có ít nhất 8 ký tự.")
        users = self._doc_tai_khoan()
        if any(u.username.casefold() == username.strip().casefold() or u.person_id.casefold() == person_id.strip().casefold() for u in users):
            raise ValueError("Tên đăng nhập hoặc mã tài khoản đã tồn tại.")
        user = User(person_id, full_name, email, phone, username, self.bam_mat_khau(password), role)
        self._luu_tai_khoan(users + [user])
        return user

    def doi_mat_khau(self, old_password, new_password):
        if self._current_user is None:
            raise PermissionError("Vui lòng đăng nhập.")
        if not self.kt_mat_khau(old_password, self._current_user.password_hash):
            raise ValueError("Mật khẩu cũ không đúng.")
        if len(new_password) < 8:
            raise ValueError("Mật khẩu mới phải có ít nhất 8 ký tự.")
        users = self._doc_tai_khoan()
        for user in users:
            if user.username == self._current_user.username:
                user.password_hash = self.bam_mat_khau(new_password)
                self._current_user = user
                break
        self._luu_tai_khoan(users)
