# Hop thoai doi mat khau va tao tai khoan
import tkinter as tk
from tkinter import ttk, messagebox

from models.user import User
from giaodienTkinter.custom_widgets import BG_CARD, BG_MAIN, FONT_BOLD, TEXT_MAIN, dat_icon


def _dat_vi_tri(hop_thoai, parent):
    """Dat hop thoai lech xuong goc tren ben trai cua cua so chinh."""
    x = parent.winfo_rootx() + 80
    y = parent.winfo_rooty() + 80
    hop_thoai.geometry(f"+{x}+{y}")


def _khoa_hop_thoai(hop_thoai):
    """Bat che do modal; neu cua so chua hien thi thi bo qua, khong bao loi."""
    try:
        hop_thoai.grab_set()
    except tk.TclError:
        pass


class DoiMatKhauDialog(tk.Toplevel):
    """Hop thoai cho nguoi dung dang dang nhap tu doi mat khau cua minh."""

    def __init__(self, parent, auth_service):
        super().__init__(parent)
        self.auth_service = auth_service

        self.title("Đổi mật khẩu")
        self.resizable(False, False)
        self.configure(bg=BG_MAIN)
        self.transient(parent)
        dat_icon(self)
        self._tao_form()
        _dat_vi_tri(self, parent)
        _khoa_hop_thoai(self)

    def _tao_form(self):
        # Ben trong LabelFrame chi dung grid
        khung = tk.LabelFrame(
            self, text=" THÔNG TIN MẬT KHẨU ", font=FONT_BOLD,
            bg=BG_CARD, fg=TEXT_MAIN, padx=16, pady=12, relief="solid", bd=1,
        )
        khung.pack(padx=16, pady=(14, 6), fill="x")
        khung.columnconfigure(1, weight=1)

        self.ent_cu = self._tao_o_mat_khau(khung, "Mật khẩu hiện tại:", 0)
        self.ent_moi = self._tao_o_mat_khau(khung, "Mật khẩu mới:", 1)
        self.ent_nhap_lai = self._tao_o_mat_khau(khung, "Nhập lại mật khẩu mới:", 2)
        self.ent_cu.focus_set()

        tk.Label(khung, text="Mật khẩu mới phải có ít nhất 8 ký tự.",
                 font=("Segoe UI", 8), bg=BG_CARD, fg="#64748B").grid(
            row=3, column=0, columnspan=2, sticky="w", pady=(4, 0))

        khung_nut = tk.Frame(self, bg=BG_MAIN)
        khung_nut.pack(pady=(4, 14))
        self.btn_luu = ttk.Button(khung_nut, text="Lưu", style="Primary.TButton", command=self.khi_luu)
        self.btn_luu.pack(side="left", padx=6)
        self.btn_huy = ttk.Button(khung_nut, text="Hủy", command=self.destroy)
        self.btn_huy.pack(side="left", padx=6)

    def _tao_o_mat_khau(self, khung, nhan, dong):
        tk.Label(khung, text=nhan, font=FONT_BOLD, bg=BG_CARD, fg=TEXT_MAIN).grid(
            row=dong, column=0, sticky="w", pady=5)
        o_nhap = ttk.Entry(khung, width=28, show="*")
        o_nhap.grid(row=dong, column=1, sticky="ew", padx=(10, 0), pady=5)
        return o_nhap

    def khi_luu(self):
        mat_khau_cu = self.ent_cu.get()
        mat_khau_moi = self.ent_moi.get()
        nhap_lai = self.ent_nhap_lai.get()

        if not mat_khau_cu or not mat_khau_moi:
            messagebox.showwarning(
                "Thiếu thông tin",
                "Vui lòng nhập mật khẩu hiện tại và mật khẩu mới.", parent=self)
            return
        if mat_khau_moi != nhap_lai:
            messagebox.showwarning(
                "Không khớp", "Mật khẩu mới và phần nhập lại chưa giống nhau.", parent=self)
            return

        try:
            self.auth_service.doi_mat_khau(mat_khau_cu, mat_khau_moi)
        except (PermissionError, ValueError, OSError) as err:
            messagebox.showerror("Không đổi được mật khẩu", str(err), parent=self)
            return

        messagebox.showinfo("Thành công", "Đã đổi mật khẩu.", parent=self)
        self.destroy()


class TaoTaiKhoanDialog(tk.Toplevel):
    """Hop thoai cho Admin tao tai khoan moi (thuong la tai khoan nhan vien)."""

    def __init__(self, parent, auth_service):
        super().__init__(parent)
        self.auth_service = auth_service
        self.o_nhap = {}

        self.title("Tạo tài khoản")
        self.resizable(False, False)
        self.configure(bg=BG_MAIN)
        self.transient(parent)
        dat_icon(self)
        self._tao_form()
        _dat_vi_tri(self, parent)
        _khoa_hop_thoai(self)

    def _tao_form(self):
        khung = tk.LabelFrame(
            self, text=" THÔNG TIN TÀI KHOẢN MỚI ", font=FONT_BOLD,
            bg=BG_CARD, fg=TEXT_MAIN, padx=16, pady=12, relief="solid", bd=1,
        )
        khung.pack(padx=16, pady=(14, 6), fill="x")
        khung.columnconfigure(1, weight=1)

        # Moi dong gom: nhan hien thi va khoa dung de lay gia tri
        cac_truong = [
            ("Mã tài khoản (VD: U03):", "ma"),
            ("Họ và tên:", "ten"),
            ("Email:", "email"),
            ("Số điện thoại:", "sdt"),
            ("Tên đăng nhập:", "user"),
            ("Mật khẩu:", "mat_khau"),
            ("Nhập lại mật khẩu:", "nhap_lai"),
        ]
        dong = 0
        for nhan, khoa in cac_truong:
            tk.Label(khung, text=nhan, font=FONT_BOLD, bg=BG_CARD, fg=TEXT_MAIN).grid(
                row=dong, column=0, sticky="w", pady=5)
            o_nhap = ttk.Entry(khung, width=30)
            if khoa == "mat_khau" or khoa == "nhap_lai":
                o_nhap.config(show="*")
            o_nhap.grid(row=dong, column=1, sticky="ew", padx=(10, 0), pady=5)
            self.o_nhap[khoa] = o_nhap
            dong += 1

        tk.Label(khung, text="Vai trò:", font=FONT_BOLD, bg=BG_CARD, fg=TEXT_MAIN).grid(
            row=dong, column=0, sticky="w", pady=5)
        self.cbo_vai_tro = ttk.Combobox(khung, values=User.VALID_ROLES, state="readonly", width=28)
        self.cbo_vai_tro.set(User.ROLE_STAFF)
        self.cbo_vai_tro.grid(row=dong, column=1, sticky="ew", padx=(10, 0), pady=5)

        tk.Label(khung, text="Mật khẩu phải có ít nhất 8 ký tự.",
                 font=("Segoe UI", 8), bg=BG_CARD, fg="#64748B").grid(
            row=dong + 1, column=0, columnspan=2, sticky="w", pady=(4, 0))
        self.o_nhap["ma"].focus_set()

        khung_nut = tk.Frame(self, bg=BG_MAIN)
        khung_nut.pack(pady=(4, 14))
        self.btn_luu = ttk.Button(khung_nut, text="Tạo tài khoản", style="Primary.TButton", command=self.khi_luu)
        self.btn_luu.pack(side="left", padx=6)
        self.btn_huy = ttk.Button(khung_nut, text="Hủy", command=self.destroy)
        self.btn_huy.pack(side="left", padx=6)

    def khi_luu(self):
        ma = self.o_nhap["ma"].get().strip()
        ten = self.o_nhap["ten"].get().strip()
        email = self.o_nhap["email"].get().strip()
        sdt = self.o_nhap["sdt"].get().strip()
        user = self.o_nhap["user"].get().strip()
        mat_khau = self.o_nhap["mat_khau"].get()
        nhap_lai = self.o_nhap["nhap_lai"].get()
        vai_tro = self.cbo_vai_tro.get()

        if not ma or not ten or not email or not sdt or not user or not mat_khau:
            messagebox.showwarning(
                "Thiếu thông tin", "Vui lòng nhập đầy đủ các ô của tài khoản mới.", parent=self)
            return
        if mat_khau != nhap_lai:
            messagebox.showwarning(
                "Không khớp", "Mật khẩu và phần nhập lại chưa giống nhau.", parent=self)
            return

        try:
            self.auth_service.tao_tai_khoan(ma, ten, email, sdt, user, mat_khau, vai_tro)
        except (PermissionError, ValueError, OSError) as err:
            messagebox.showerror("Không tạo được tài khoản", str(err), parent=self)
            return

        messagebox.showinfo(
            "Thành công", f"Đã tạo tài khoản '{user}' với vai trò {vai_tro}.", parent=self)
        self.destroy()
