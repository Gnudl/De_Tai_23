# Giao diện đăng nhập
import tkinter as tk
from tkinter import ttk, messagebox

from giaodienTkinter.custom_widgets import (
    BG_CARD,
    BG_MAIN,
    FONT_BOLD,
    FONT_MAIN,
    FONT_TITLE,
    TEXT_MAIN,
    TEXT_SUB,
    apply_modern_style,
    load_logo,
    set_app_icon,
)


class LoginWindow(tk.Tk):
    def __init__(self, auth_service, on_login_success):
        super().__init__()
        self.auth_service = auth_service
        self.on_login_success = on_login_success

        self.title("Đăng Nhập - Hệ Thống Quản Lý Tuyển Dụng")
        self.resizable(False, False)
        apply_modern_style(self)
        set_app_icon(self)
        self._build_gd()
        self._center_window(430, self.winfo_reqheight())

    # Căn giữa màn hình
    def _center_window(self, width, height):
        self.update_idletasks()
        width = max(width, self.winfo_reqwidth())
        height = max(height, self.winfo_reqheight())
        screen_width = self.winfo_screenwidth()
        screen_height = self.winfo_screenheight()
        x = max(0, (screen_width // 2) - (width // 2))
        y = max(0, (screen_height // 2) - (height // 2))
        self.geometry(f"{width}x{height}+{x}+{y}")

    def _build_gd(self):
        # Logo chương trình (thiếu file logo thì bỏ qua, không làm chương trình lỗi)
        self.logo_image = load_logo(self, 76)
        if self.logo_image is not None:
            self.logo_label = tk.Label(self, image=self.logo_image, bg=BG_MAIN)
            self.logo_label.pack(pady=(18, 6))

        # Tiêu đề
        lbl_header = tk.Label(self, text="HỆ THỐNG QUẢN LÝ TUYỂN DỤNG",
                              font=FONT_TITLE, bg=BG_MAIN, fg=TEXT_MAIN)
        lbl_header.pack(padx=15, pady=(4, 2))

        lbl_sub = tk.Label(self, text="Vui lòng đăng nhập để tiếp tục làm việc",
                           font=FONT_MAIN, bg=BG_MAIN, fg=TEXT_SUB)
        lbl_sub.pack(pady=(0, 12))

        # Khung đăng nhập (bên trong LabelFrame chỉ dùng grid)
        frame_login = tk.LabelFrame(
            self, text=" THÔNG TIN TÀI KHOẢN ", font=FONT_BOLD,
            bg=BG_CARD, fg=TEXT_MAIN, padx=16, pady=14,
            relief="solid", bd=1,
        )
        frame_login.pack(padx=28, pady=4, fill="x")
        frame_login.columnconfigure(1, weight=1)

        tk.Label(frame_login, text="Tên đăng nhập:", font=FONT_BOLD,
                 bg=BG_CARD, fg=TEXT_MAIN).grid(row=0, column=0, sticky="w", pady=6)
        self.ent_username = ttk.Entry(frame_login, width=24, font=("Segoe UI", 10))
        self.ent_username.grid(row=0, column=1, sticky="ew", padx=(10, 0), pady=6)
        self.ent_username.focus_set()

        tk.Label(frame_login, text="Mật khẩu:", font=FONT_BOLD,
                 bg=BG_CARD, fg=TEXT_MAIN).grid(row=1, column=0, sticky="w", pady=6)
        self.ent_password = ttk.Entry(frame_login, width=24, show="*", font=("Segoe UI", 10))
        self.ent_password.grid(row=1, column=1, sticky="ew", padx=(10, 0), pady=6)

        # Hiện/ẩn mật khẩu
        self.show_password = tk.BooleanVar(value=False)
        self.check_show_password = ttk.Checkbutton(
            frame_login, text="Hiện mật khẩu",
            variable=self.show_password,
            command=self.toggle_password_visibility,
        )
        self.check_show_password.grid(row=2, column=1, sticky="w", padx=(10, 0), pady=(2, 4))

        # Bắt sự kiện phím Enter
        self.ent_username.bind("<Return>", lambda e: self.ent_password.focus_set())
        self.ent_password.bind("<Return>", lambda e: self.do_login())

        # Nút đăng nhập màu xanh dương
        self.btn_login = ttk.Button(
            self, text="ĐĂNG NHẬP", style="Primary.TButton", command=self.do_login
        )
        self.btn_login.pack(pady=(14, 18), ipadx=18, ipady=2)

    def toggle_password_visibility(self):
        self.ent_password.config(show="" if self.show_password.get() else "*")

    def do_login(self):
        username = self.ent_username.get().strip()
        password = self.ent_password.get()

        if not username:
            messagebox.showwarning("Thiếu thông tin",
                                   "Vui lòng nhập tên đăng nhập", parent=self)
            self.ent_username.focus_set()
            return
        if not password:
            messagebox.showwarning("Thiếu thông tin",
                                   "Vui lòng nhập mật khẩu", parent=self)
            self.ent_password.focus_set()
            return
        try:
            user = self.auth_service.login(username, password)
        except Exception as e:
            messagebox.showerror("Lỗi đăng nhập",
                                 f"Không thể đăng nhập do lỗi hệ thống:\n{e}", parent=self)
            return

        if user is None:
            messagebox.showerror("Đăng nhập thất bại",
                                 "Tên đăng nhập hoặc mật khẩu không đúng.", parent=self)
            self.ent_password.delete(0, tk.END)
            self.ent_password.focus_set()
            return

        self.destroy()
        self.on_login_success(user)
