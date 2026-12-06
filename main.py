"""Diem khoi dong cua chuong trinh - ban giao dien Tkinter.

Chay:  python main.py
(Ban dong lenh cu duoc giu trong main_cli.py:  python main_cli.py)
"""
import tkinter as tk
from tkinter import messagebox

from services.file_manager import FileManager, JSONCorruptedError, lay_thu_muc_goc
from services.auth_service import AuthService
from services.recruitment_mgr import RecruitmentManager
from services.job_crawler import JobCrawler
from giaodienTkinter import LoginWindow, MainWindow


def hien_loi_chinh(message):
    # Hien hop thoai loi ma khong can cua so chinh
    root = tk.Tk()
    root.withdraw()
    messagebox.showerror("Không thể mở dữ liệu", message, parent=root)
    root.destroy()


def main(base_dir=None):
    if base_dir is None:
        base_dir = lay_thu_muc_goc()
    auth_service = None
    try:
        file_manager = FileManager(base_dir)
        auth_service = AuthService(file_manager)
        manager = RecruitmentManager(file_manager, auth_service=auth_service)
        crawler = JobCrawler(file_manager)

        # Vong lap: Dang nhap -> Cua so chinh -> Dang xuat thi quay lai Dang nhap
        while True:
            session = {}
            login = LoginWindow(auth_service, lambda user: session.update(user=user))
            login.mainloop()
            user = session.get("user")
            if user is None:  # dong cua so dang nhap bang nut X -> thoat chuong trinh
                break

            state = {"logout": False}
            window = MainWindow(auth_service, manager, crawler, user,
                                lambda: state.update(logout=True))
            window.mainloop()
            if not state["logout"]:  # dong bang nut X hoac menu Thoat -> thoat chuong trinh
                break
    except (OSError, ValueError, JSONCorruptedError) as error:
        hien_loi_chinh(str(error))
    finally:
        if auth_service is not None:
            auth_service.dang_xuat()


if __name__ == "__main__":
    main()
