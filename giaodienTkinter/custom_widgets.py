import sys
import tkinter as tk
from tkinter import ttk
from pathlib import Path

from models.candidate import Candidate

# Bảng màu & font đồng bộ Modern Light
BG_MAIN = "#F8FAFC"
BG_CARD = "#FFFFFF"
TEXT_MAIN = "#1E293B"
TEXT_SUB = "#64748B"
BORDER_COLOR = "#CBD5E1"
PRIMARY = "#2563EB"
PRIMARY_HOVER = "#1D4ED8"
DANGER = "#DC2626"
DANGER_HOVER = "#B91C1C"

FONT_MAIN = ("Segoe UI", 9)
FONT_BOLD = ("Segoe UI", 9, "bold")
FONT_TITLE = ("Segoe UI", 13, "bold")


def apply_modern_style(root):
    """Áp dụng giao diện sáng hiện đại (Modern Light) bằng ttk.Style chuẩn."""
    root.configure(bg=BG_MAIN)
    style = ttk.Style(root)
    try:
        style.theme_use("clam")
    except tk.TclError:
        pass

    style.configure(".", font=FONT_MAIN, background=BG_MAIN, foreground=TEXT_MAIN)
    style.configure("TFrame", background=BG_MAIN)
    style.configure("TLabel", background=BG_MAIN, foreground=TEXT_MAIN, font=FONT_MAIN)
    style.configure("TCheckbutton", background=BG_CARD, foreground=TEXT_MAIN, font=FONT_MAIN)

    # Nút mặc định (trung tính)
    style.configure("TButton", font=FONT_BOLD, padding=(10, 5),
                    background="#E2E8F0", foreground=TEXT_MAIN, borderwidth=0)
    style.map("TButton",
              background=[("disabled", "#F1F5F9"), ("active", "#CBD5E1")],
              foreground=[("disabled", "#94A3B8")])

    # Nút hành động chính (xanh dương)
    style.configure("Primary.TButton", font=FONT_BOLD, padding=(12, 5),
                    background=PRIMARY, foreground="#FFFFFF", borderwidth=0)
    style.map("Primary.TButton",
              background=[("disabled", "#93C5FD"), ("active", PRIMARY_HOVER)],
              foreground=[("disabled", "#F8FAFC")])

    # Nút nguy hiểm / Xóa (đỏ)
    style.configure("Danger.TButton", font=FONT_BOLD, padding=(12, 5),
                    background=DANGER, foreground="#FFFFFF", borderwidth=0)
    style.map("Danger.TButton",
              background=[("disabled", "#FCA5A5"), ("active", DANGER_HOVER)],
              foreground=[("disabled", "#FEF2F2")])

    # Ô nhập liệu & Combobox
    style.configure("TEntry", padding=(5, 3), fieldbackground=BG_CARD, foreground=TEXT_MAIN)
    style.configure("TCombobox", padding=(5, 3), fieldbackground=BG_CARD, foreground=TEXT_MAIN)

    # Tab Notebook (ẩn thanh tab khi chuyển màn hình bằng Menu trên cùng)
    style.configure("TNotebook", background=BG_MAIN, borderwidth=0)
    style.configure("Hidden.TNotebook", background=BG_MAIN, borderwidth=0, tabmargins=0)
    style.layout("Hidden.TNotebook.Tab", [])

    # Bảng dữ liệu Treeview
    style.configure("Treeview", font=FONT_MAIN, rowheight=26,
                    background=BG_CARD, fieldbackground=BG_CARD, foreground=TEXT_MAIN)
    style.configure("Treeview.Heading", font=FONT_BOLD, padding=(6, 6),
                    background="#EFF6FF", foreground=TEXT_MAIN, relief="flat")
    style.map("Treeview", background=[("selected", "#DBEAFE")], foreground=[("selected", "#1E3A8A")])
    return style


def _get_asset_dir():
    if getattr(sys, "frozen", False) and hasattr(sys, "_MEIPASS"):
        return Path(sys._MEIPASS) / "giaodienTkinter"
    return Path(__file__).resolve().parent


ASSET_DIR = _get_asset_dir()
ICO_PATH = ASSET_DIR / "bieutuongCT(ico).ico"
PNG_PATH = ASSET_DIR / "bieutuongCT.png"


def load_logo(master, target_size=80):
    """Nạp logo đã thu nhỏ. Dùng Pillow nếu có, không thì dùng PhotoImage thuần của Tk."""
    try:
        from PIL import Image, ImageTk
        with Image.open(PNG_PATH) as img:
            img = img.convert("RGBA")
            img.thumbnail((target_size, target_size))
            return ImageTk.PhotoImage(img, master=master)
    except Exception:
        pass
    try:
        img = tk.PhotoImage(master=master, file=str(PNG_PATH))
        return img.subsample(max(1, round(img.width() / target_size)))
    except Exception:
        return None  # thiếu logo thì vẫn chạy bình thường


def set_app_icon(window):
    """Đặt icon cửa sổ; .ico chỉ chạy trên Windows nên có phương án dự phòng."""
    try:
        window.iconbitmap(str(ICO_PATH))
        return
    except tk.TclError:
        pass
    icon = load_logo(window, 64)
    if icon is not None:
        window.iconphoto(True, icon)
        window._app_icon = icon  # giữ tham chiếu để ảnh không bị thu hồi


class CandidateCard(tk.Frame):  # chi tiết ứng viên
    STATUS_COLORS = {
        Candidate.STATUS_NOP_HO_SO: "#2563EB",
        Candidate.STATUS_DUYET_CV: "#0D9488",
        Candidate.STATUS_PV_VONG_1: "#D97706",
        Candidate.STATUS_PV_VONG_2: "#EA580C",
        Candidate.STATUS_DAT_OFFER: "#16A34A",
        Candidate.STATUS_LOAI: "#DC2626",
    }
    DEFAULT_COLOR = "#94A3B8"
    NAME_COLOR = TEXT_MAIN

    def __init__(self, parent, *args, **kwargs):
        kwargs.setdefault("bg", BG_MAIN)
        super().__init__(parent, *args, **kwargs)
        # highlightthickness > 0 thì viền đổi màu theo trạng thái mới hiện ra
        self.card_frame = tk.LabelFrame(
            self, text=" HỒ SƠ ỨNG VIÊN ĐƯỢC CHỌN ",
            font=FONT_BOLD, bg=BG_CARD, fg=TEXT_MAIN,
            padx=14, pady=8, relief="flat", bd=1,
            highlightthickness=2,
        )
        self.card_frame.pack(fill="both", expand=True, padx=2, pady=2)
        self._build_widgets()
        self.clear()

    def _add_field(self, row, col, caption, value_font=FONT_MAIN):
        tk.Label(self.card_frame, text=caption, font=FONT_BOLD,
                 bg=BG_CARD, fg=TEXT_SUB, anchor="w").grid(row=row, column=col, sticky="w", pady=2)
        value = tk.Label(self.card_frame, text="--", font=value_font,
                         bg=BG_CARD, fg=TEXT_MAIN, anchor="w")
        value.grid(row=row, column=col + 1, sticky="w", padx=(6, 18), pady=2)
        return value

    def _build_widgets(self):
        # Hàng đầu: Tên ứng viên bên trái, huy hiệu trạng thái bên phải
        self.lbl_name = tk.Label(self.card_frame, text="Chưa chọn ứng viên",
                                 font=("Segoe UI", 11, "bold"), anchor="w",
                                 bg=BG_CARD, fg=self.NAME_COLOR)
        self.lbl_name.grid(row=0, column=0, columnspan=4, sticky="w", pady=(0, 2))

        self.lbl_status = tk.Label(self.card_frame, text="Chưa chọn",
                                   font=FONT_BOLD, fg="white",
                                   bg=self.DEFAULT_COLOR, padx=10, pady=2, relief="flat")
        self.lbl_status.grid(row=0, column=4, columnspan=2, sticky="e", pady=(0, 2))

        self.lbl_position = tk.Label(self.card_frame, text="Vị trí: --",
                                     font=("Segoe UI", 9, "italic"), anchor="w",
                                     bg=BG_CARD, fg=TEXT_SUB)
        self.lbl_position.grid(row=1, column=0, columnspan=6, sticky="w", pady=(0, 6))

        ttk.Separator(self.card_frame, orient="horizontal").grid(
            row=2, column=0, columnspan=6, sticky="ew", pady=(0, 6))

        # Bố cục 3 cột ngang gọn gàng để tiết kiệm chiều cao cho bảng danh sách
        self.lbl_id = self._add_field(3, 0, "Mã ID:")
        self.lbl_cccd = self._add_field(3, 2, "Số CCCD:")
        self.lbl_phone = self._add_field(3, 4, "Điện thoại:")

        self.lbl_email = self._add_field(4, 0, "Email:")
        self.lbl_experience = self._add_field(4, 2, "Kinh nghiệm:")
        self.lbl_score = self._add_field(4, 4, "Điểm PV:", ("Segoe UI", 10, "bold"))

        self.lbl_source = self._add_field(5, 0, "Nguồn:")

        for col in (1, 3, 5):
            self.card_frame.columnconfigure(col, weight=1)

    def update_candidate(self, candidate):  # cập nhật giao diện thẻ
        if not candidate:
            self.clear()
            return

        self.lbl_name.config(text=candidate.full_name, fg=self.NAME_COLOR)
        self.lbl_position.config(text=f"Vị trí ứng tuyển: {candidate.position_id}")
        self.lbl_id.config(text=candidate.person_id)
        self.lbl_cccd.config(text=candidate.cccd or "--")
        self.lbl_email.config(text=candidate.email)
        self.lbl_phone.config(text=candidate.phone)
        self.lbl_experience.config(text=f"{candidate.experience_years:g} năm")
        self.lbl_source.config(text=candidate.source)

        score = candidate.interview_score
        score_color = "#16A34A" if score >= 80 else ("#D97706" if score >= 50 else "#DC2626")
        self.lbl_score.config(text=f"{score:.1f} / 100", fg=score_color)

        status_color = self.STATUS_COLORS.get(candidate.status, self.DEFAULT_COLOR)
        self.lbl_status.config(text=candidate.status, bg=status_color)
        self.card_frame.config(highlightbackground=status_color, highlightcolor=status_color)

    def clear(self):  # khôi phục trạng thái mặc định
        self.lbl_name.config(text="Chưa chọn ứng viên", fg=TEXT_SUB)
        self.lbl_position.config(text="Bấm vào một dòng trong danh sách để xem chi tiết")
        self.lbl_id.config(text="--")
        self.lbl_cccd.config(text="--")
        self.lbl_email.config(text="--")
        self.lbl_phone.config(text="--")
        self.lbl_experience.config(text="--")
        self.lbl_source.config(text="--")
        self.lbl_score.config(text="--", fg=self.NAME_COLOR)
        self.lbl_status.config(text="Chưa chọn", bg=self.DEFAULT_COLOR)
        self.card_frame.config(highlightbackground=self.DEFAULT_COLOR,
                               highlightcolor=self.DEFAULT_COLOR)
