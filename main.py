"""Điểm khởi động của chương trình - bản giao diện Tkinter.

Chạy:  python main.py
(Bản dòng lệnh cũ được giữ trong main_cli.py:  python main_cli.py)
"""
from pathlib import Path
import tkinter as tk
from tkinter import messagebox

from services.file_manager import FileManager, JSONCorruptedError
from services.auth_service import AuthService
from services.recruitment_mgr import RecruitmentManager
from services.job_crawler import JobCrawler
from giaodienTkinter import LoginWindow, MainWindow


def show_fatal_error(message):
    # Hiện hộp thoại lỗi mà không cần cửa sổ chính
    root = tk.Tk()
    root.withdraw()
    messagebox.showerror("Không thể mở dữ liệu", message, parent=root)
    root.destroy()


def main(base_dir=None):
    if base_dir is None:
        base_dir = Path(__file__).resolve().parent
    auth_service = None
    try:
        file_manager = FileManager(base_dir)
        auth_service = AuthService(file_manager)
        manager = RecruitmentManager(file_manager, auth_service=auth_service)
        crawler = JobCrawler(file_manager)

        # Vòng lặp: Đăng nhập -> Cửa sổ chính -> (Đăng xuất thì quay lại Đăng nhập)
        while True:
            session = {}
            login = LoginWindow(auth_service, lambda user: session.update(user=user))
            login.mainloop()
            user = session.get("user")
            if user is None:  # đóng cửa sổ đăng nhập bằng nút X -> thoát chương trình
                break

            state = {"logout": False}
            window = MainWindow(auth_service, manager, crawler, user,
                                lambda: state.update(logout=True))
            window.mainloop()
            if not state["logout"]:  # đóng bằng nút X hoặc menu Thoát -> thoát chương trình
                break
    except (OSError, ValueError, JSONCorruptedError) as error:
        show_fatal_error(str(error))
    finally:
        if auth_service is not None:
            auth_service.logout()


if __name__ == "__main__":
    main()
