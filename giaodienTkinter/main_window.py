import tkinter as tk
from tkinter import ttk, messagebox
import threading
import queue
from datetime import datetime
from tkcalendar import DateEntry

from models.candidate import Candidate
from models.job_position import JobPosition
from models.interview import Interview
from giaodienTkinter.candidate_view import CandidateView
from giaodienTkinter.funnel_canvas import FunnelCanvas
from giaodienTkinter.custom_widgets import (
    BG_CARD,
    BG_MAIN,
    FONT_BOLD,
    FONT_MAIN,
    TEXT_MAIN,
    TEXT_SUB,
    apply_modern_style,
    set_app_icon,
)


class MainWindow(tk.Tk):
    def __init__(self, auth_service, recruitment_mgr,
                 job_crawler, current_user, on_logout):
        super().__init__()
        self.auth_service = auth_service
        self.recruitment_mgr = recruitment_mgr
        self.job_crawler = job_crawler
        self.current_user = current_user
        self.on_logout = on_logout
        self._crawl_queue = queue.Queue()
        self.selected_job_id = None
        self._editing_interview_date = None
        # Chỉ Admin được thêm / sửa / xóa vị trí tuyển dụng
        self.can_edit = current_user.is_admin()

        self.title("Hệ thống Quản lý Tuyển dụng - Đề tài 23")
        self.minsize(980, 640)
        apply_modern_style(self)
        set_app_icon(self)

        self._build_menu()
        # Thanh trạng thái pack TRƯỚC notebook để không bị ẩn khi cửa sổ nhỏ
        self._build_status_bar()
        self._build_tabs()
        self._center_window(1120, 720)

    def _center_window(self, width, height):
        self.update_idletasks()
        width = min(width, self.winfo_screenwidth() - 20)
        height = min(height, self.winfo_screenheight() - 80)
        x = max(0, (self.winfo_screenwidth() // 2) - (width // 2))
        y = max(0, (self.winfo_screenheight() // 2) - (height // 2) - 20)
        self.geometry(f"{width}x{height}+{x}+{y}")

    def _build_menu(self):
        menubar = tk.Menu(self)

        menu_system = tk.Menu(menubar, tearoff=0)
        menu_system.add_command(label="Đăng xuất", command=self.do_logout)
        menu_system.add_separator()
        menu_system.add_command(label="Thoát", command=self.destroy)
        menubar.add_cascade(label="Hệ thống", menu=menu_system)

        menu_mgmt = tk.Menu(menubar, tearoff=0)
        menu_mgmt.add_command(label="Ứng viên", command=lambda: self.notebook.select(0))
        menu_mgmt.add_command(label="Vị trí tuyển dụng", command=lambda: self.notebook.select(1))
        menu_mgmt.add_command(label="Lịch phỏng vấn", command=lambda: self.notebook.select(2))
        menubar.add_cascade(label="Quản lý", menu=menu_mgmt)

        menu_stats = tk.Menu(menubar, tearoff=0)
        menu_stats.add_command(label="Phễu & Nguồn ứng viên", command=lambda: self.notebook.select(3))
        menubar.add_cascade(label="Thống kê", menu=menu_stats)

        menu_crawl = tk.Menu(menubar, tearoff=0)
        menu_crawl.add_command(label="Crawl tin IT", command=lambda: self.notebook.select(4))
        menubar.add_cascade(label="Crawl dữ liệu", menu=menu_crawl)

        self.config(menu=menubar)

    def _build_tabs(self):
        self.notebook = ttk.Notebook(self, style="Hidden.TNotebook")
        self.notebook.pack(fill="both", expand=True)

        # Tab 0: Quản lý Ứng viên
        self.tab_candidates = CandidateView(
            self.notebook,
            recruitment_mgr=self.recruitment_mgr,
            current_user=self.current_user,
            on_data_changed=self.on_candidate_data_changed,
        )
        self.notebook.add(self.tab_candidates, text=" Ứng viên ")

        # Tab 1: Quản lý Vị trí Tuyển dụng
        self.tab_jobs = tk.Frame(self.notebook, bg=BG_MAIN)
        self._build_jobs_tab()
        self.notebook.add(self.tab_jobs, text=" Vị trí tuyển dụng ")

        # Tab 2: Quản lý Lịch phỏng vấn
        self.tab_interviews = tk.Frame(self.notebook, bg=BG_MAIN)
        self._build_interview_tab()
        self.notebook.add(self.tab_interviews, text=" Lịch phỏng vấn ")

        # Tab 3: Thống kê (Biểu đồ phễu + Nguồn ứng viên)
        self.tab_stats = tk.Frame(self.notebook, bg=BG_MAIN)
        self._build_stats_tab()
        self.notebook.add(self.tab_stats, text=" Thống kê ")

        # Tab 4: Crawl Tin IT
        self.tab_crawler = tk.Frame(self.notebook, bg=BG_MAIN)
        self._build_crawler_tab()
        self.notebook.add(self.tab_crawler, text=" Crawl tin IT ")

    # ------------------------------------------------------------------ tab vị trí
    def _build_jobs_tab(self):
        parent = self.tab_jobs
        self.job_form_frame = tk.LabelFrame(
            parent, text=" THÔNG TIN VỊ TRÍ TUYỂN DỤNG ", font=FONT_BOLD,
            bg=BG_CARD, fg=TEXT_MAIN, padx=12, pady=8, relief="solid", bd=1,
        )
        self.job_form_frame.pack(fill="x", padx=10, pady=8)

        jf = self.job_form_frame
        jf.columnconfigure(3, weight=1)
        jf.columnconfigure(5, weight=1)

        tk.Label(jf, text="Mã vị trí:*", font=FONT_BOLD, bg=BG_CARD, fg=TEXT_MAIN).grid(
            row=0, column=0, sticky="w", pady=4)
        self.ent_job_id = ttk.Entry(jf, width=16)
        self.ent_job_id.grid(row=0, column=1, sticky="w", padx=6, pady=4)

        tk.Label(jf, text="Tiêu đề:*", font=FONT_BOLD, bg=BG_CARD, fg=TEXT_MAIN).grid(
            row=0, column=2, sticky="w", padx=(10, 0), pady=4)
        self.ent_job_title = ttk.Entry(jf, width=28)
        self.ent_job_title.grid(row=0, column=3, sticky="ew", padx=6, pady=4)

        tk.Label(jf, text="Phòng ban:*", font=FONT_BOLD, bg=BG_CARD, fg=TEXT_MAIN).grid(
            row=0, column=4, sticky="w", padx=(10, 0), pady=4)
        self.ent_job_dept = ttk.Entry(jf, width=20)
        self.ent_job_dept.grid(row=0, column=5, sticky="ew", padx=6, pady=4)

        tk.Label(jf, text="Lương tối thiểu:*", font=FONT_BOLD, bg=BG_CARD, fg=TEXT_MAIN).grid(
            row=1, column=0, sticky="w", pady=4)
        self.ent_job_min = ttk.Entry(jf, width=16)
        self.ent_job_min.grid(row=1, column=1, sticky="w", padx=6, pady=4)

        tk.Label(jf, text="Lương tối đa:*", font=FONT_BOLD, bg=BG_CARD, fg=TEXT_MAIN).grid(
            row=1, column=2, sticky="w", padx=(10, 0), pady=4)
        self.ent_job_max = ttk.Entry(jf, width=28)
        self.ent_job_max.grid(row=1, column=3, sticky="ew", padx=6, pady=4)

        tk.Label(jf, text="Chỉ tiêu:*", font=FONT_BOLD, bg=BG_CARD, fg=TEXT_MAIN).grid(
            row=1, column=4, sticky="w", padx=(10, 0), pady=4)
        self.ent_job_quota = ttk.Entry(jf, width=20)
        self.ent_job_quota.grid(row=1, column=5, sticky="ew", padx=6, pady=4)

        tk.Label(jf, text="Trạng thái:", font=FONT_BOLD, bg=BG_CARD, fg=TEXT_MAIN).grid(
            row=2, column=0, sticky="w", pady=4)
        self.cbo_job_status = ttk.Combobox(
            jf, values=JobPosition.VALID_STATUSES, width=14, state="readonly",
        )
        self.cbo_job_status.grid(row=2, column=1, sticky="w", padx=6, pady=4)
        self.cbo_job_status.set(JobPosition.STATUS_DANG_TUYEN)

        tk.Label(jf, text="Yêu cầu:", font=FONT_BOLD, bg=BG_CARD, fg=TEXT_MAIN).grid(
            row=2, column=2, sticky="w", padx=(10, 0), pady=4)
        self.ent_job_req = ttk.Entry(jf, width=28)
        self.ent_job_req.grid(row=2, column=3, columnspan=3, sticky="ew", padx=6, pady=4)

        btn_box = tk.Frame(jf, bg=BG_CARD)
        btn_box.grid(row=3, column=0, columnspan=6, sticky="ew", pady=(10, 2))

        self.btn_job_add = ttk.Button(
            btn_box, text="Thêm vị trí", style="Primary.TButton", command=self.on_btn_job_add
        )
        self.btn_job_add.pack(side="left", padx=(0, 6))

        self.btn_job_update = ttk.Button(btn_box, text="Cập nhật", command=self.on_btn_job_update)
        self.btn_job_update.pack(side="left", padx=4)

        self.btn_job_delete = ttk.Button(
            btn_box, text="Xóa vị trí", style="Danger.TButton", command=self.on_btn_job_delete
        )
        self.btn_job_delete.pack(side="left", padx=4)

        self.btn_job_clear = ttk.Button(btn_box, text="Làm mới form", command=self.clear_job_form)
        self.btn_job_clear.pack(side="left", padx=4)

        if not self.can_edit:
            for btn in (self.btn_job_add, self.btn_job_update, self.btn_job_delete):
                btn.config(state="disabled")

        self.job_table_frame = tk.LabelFrame(
            parent, text=" DANH SÁCH VỊ TRÍ TUYỂN DỤNG ", font=FONT_BOLD,
            bg=BG_CARD, fg=TEXT_MAIN, padx=10, pady=8, relief="solid", bd=1,
        )
        self.job_table_frame.pack(fill="both", expand=True, padx=10, pady=(0, 8))

        columns = ("id", "title", "dept", "min_sal", "max_sal", "quota", "status")
        self.job_tree = ttk.Treeview(self.job_table_frame, columns=columns, show="headings",
                                     height=12, selectmode="browse")

        self.job_tree.heading("id", text="Mã vị trí")
        self.job_tree.heading("title", text="Tiêu đề chức danh")
        self.job_tree.heading("dept", text="Phòng ban")
        self.job_tree.heading("min_sal", text="Lương tối thiểu")
        self.job_tree.heading("max_sal", text="Lương tối đa")
        self.job_tree.heading("quota", text="Chỉ tiêu")
        self.job_tree.heading("status", text="Trạng thái")

        self.job_tree.column("id", width=100, anchor="center")
        self.job_tree.column("title", width=270, anchor="w")
        self.job_tree.column("dept", width=170, anchor="w")
        self.job_tree.column("min_sal", width=150, anchor="e")
        self.job_tree.column("max_sal", width=150, anchor="e")
        self.job_tree.column("quota", width=80, anchor="center")
        self.job_tree.column("status", width=110, anchor="center")

        scroll_job = ttk.Scrollbar(self.job_table_frame, orient="vertical", command=self.job_tree.yview)
        self.job_tree.configure(yscrollcommand=scroll_job.set)

        self.job_tree.grid(row=0, column=0, sticky="nsew")
        scroll_job.grid(row=0, column=1, sticky="ns")

        self.job_table_frame.grid_rowconfigure(0, weight=1)
        self.job_table_frame.grid_columnconfigure(0, weight=1)

        self.job_tree.bind("<<TreeviewSelect>>", self.on_job_tree_select)
        self.refresh_job_list()

    def refresh_job_list(self):
        self.job_tree.delete(*self.job_tree.get_children())
        for j in self.recruitment_mgr.get_jobs():
            self.job_tree.insert("", "end", iid=j.position_id, values=(
                j.position_id,
                j.title,
                j.department,
                f"{j.min_salary:,.0f}",
                f"{j.max_salary:,.0f}",
                j.quota,
                j.status,
            ))

    def on_job_tree_select(self, event):
        selected = self.job_tree.selection()
        if not selected:
            return
        job = self.recruitment_mgr.get_job_by_id(selected[0])
        if not job:
            return

        self.selected_job_id = job.position_id

        self.ent_job_id.config(state="normal")
        self.ent_job_id.delete(0, "end")
        self.ent_job_id.insert(0, job.position_id)
        self.ent_job_id.config(state="disabled")

        self.ent_job_title.delete(0, "end")
        self.ent_job_title.insert(0, job.title)

        self.ent_job_dept.delete(0, "end")
        self.ent_job_dept.insert(0, job.department)

        self.ent_job_min.delete(0, "end")
        self.ent_job_min.insert(0, str(int(job.min_salary)))

        self.ent_job_max.delete(0, "end")
        self.ent_job_max.insert(0, str(int(job.max_salary)))

        self.ent_job_quota.delete(0, "end")
        self.ent_job_quota.insert(0, str(job.quota))

        self.cbo_job_status.set(job.status)

        self.ent_job_req.delete(0, "end")
        self.ent_job_req.insert(0, job.requirements)

    def clear_job_form(self):
        self.selected_job_id = None
        self.ent_job_id.config(state="normal")
        self.ent_job_id.delete(0, "end")
        self.ent_job_title.delete(0, "end")
        self.ent_job_dept.delete(0, "end")
        self.ent_job_min.delete(0, "end")
        self.ent_job_max.delete(0, "end")
        self.ent_job_quota.delete(0, "end")
        self.ent_job_req.delete(0, "end")
        self.cbo_job_status.set(JobPosition.STATUS_DANG_TUYEN)
        if self.job_tree.selection():
            self.job_tree.selection_remove(self.job_tree.selection())

    def _read_job_from_form(self):
        j_id = self.ent_job_id.get().strip()
        title = self.ent_job_title.get().strip()
        dept = self.ent_job_dept.get().strip()
        min_str = self.ent_job_min.get().strip()
        max_str = self.ent_job_max.get().strip()
        quota_str = self.ent_job_quota.get().strip()
        status = self.cbo_job_status.get().strip()
        requirements = self.ent_job_req.get().strip()

        if not j_id:
            raise ValueError("Vui lòng nhập Mã vị trí.")
        if not title:
            raise ValueError("Vui lòng nhập Tiêu đề vị trí.")
        if not dept:
            raise ValueError("Vui lòng nhập Phòng ban.")

        try:
            min_sal = float(min_str)
            max_sal = float(max_str)
        except ValueError:
            raise ValueError("Lương phải là số hợp lệ (ví dụ: 15000000), "
                             "không dùng dấu chấm hoặc phẩy ngăn cách.")

        try:
            quota = int(quota_str)
        except ValueError:
            raise ValueError("Chỉ tiêu tuyển dụng phải là số nguyên.")

        return JobPosition(
            position_id=j_id,
            title=title,
            department=dept,
            min_salary=min_sal,
            max_salary=max_sal,
            quota=quota,
            status=status,
            requirements=requirements,
        )

    def on_btn_job_add(self):
        if self.selected_job_id:
            messagebox.showwarning(
                "Cảnh báo",
                "Đang chọn một vị trí có sẵn.\nHãy bấm 'Làm mới form' trước khi thêm vị trí mới.")
            return
        try:
            job = self._read_job_from_form()
            self.recruitment_mgr.create_job(job)
            messagebox.showinfo("Thành công", f"Đã thêm vị trí '{job.title}' thành công.")
            self.clear_job_form()
            self.refresh_job_list()
            self.tab_candidates.refresh_positions()
        except PermissionError as e:
            messagebox.showerror("Không có quyền", str(e))
        except (ValueError, TypeError) as e:
            messagebox.showerror("Lỗi dữ liệu", str(e))
        except Exception as e:
            messagebox.showerror("Lỗi hệ thống", f"Không thể thêm vị trí: {e}")

    def on_btn_job_update(self):
        if not self.selected_job_id:
            messagebox.showwarning("Cảnh báo", "Vui lòng chọn một vị trí để cập nhật.")
            return
        try:
            self.ent_job_id.config(state="normal")
            try:
                job = self._read_job_from_form()
            finally:
                self.ent_job_id.config(state="disabled")

            self.recruitment_mgr.update_job(job)
            messagebox.showinfo("Thành công", f"Đã cập nhật vị trí '{job.title}' thành công.")
            self.refresh_job_list()
            self.tab_candidates.refresh_positions()
        except PermissionError as e:
            messagebox.showerror("Không có quyền", str(e))
        except (ValueError, TypeError) as e:
            messagebox.showerror("Lỗi dữ liệu", str(e))
        except Exception as e:
            messagebox.showerror("Lỗi hệ thống", f"Không thể cập nhật: {e}")

    def on_btn_job_delete(self):
        if not self.selected_job_id:
            messagebox.showwarning("Cảnh báo", "Vui lòng chọn một vị trí để xóa.")
            return
        job_id = self.selected_job_id
        if not messagebox.askyesno("Xác nhận", f"Bạn có chắc muốn xóa vị trí '{job_id}'?"):
            return
        try:
            self.recruitment_mgr.delete_job(job_id, current_user=self.current_user)
            messagebox.showinfo("Thành công", f"Đã xóa vị trí '{job_id}'.")
            self.clear_job_form()
            self.refresh_job_list()
            self.tab_candidates.refresh_positions()
        except PermissionError as e:
            messagebox.showerror("Không có quyền", str(e))
        except ValueError as e:
            messagebox.showerror("Ràng buộc dữ liệu", str(e))
        except Exception as e:
            messagebox.showerror("Lỗi hệ thống", f"Không thể xóa: {e}")

    # ------------------------------------------------------------------ tab lịch phỏng vấn
    def _build_interview_tab(self):
        parent = self.tab_interviews

        form = tk.LabelFrame(
            parent, text=" LẬP LỊCH PHỎNG VẤN ", font=FONT_BOLD,
            bg=BG_CARD, fg=TEXT_MAIN, padx=12, pady=8, relief="solid", bd=1,
        )
        form.pack(fill="x", padx=10, pady=8)
        form.columnconfigure(1, weight=1)
        form.columnconfigure(3, weight=1)

        tk.Label(form, text="Mã lịch:*", font=FONT_BOLD, bg=BG_CARD, fg=TEXT_MAIN).grid(
            row=0, column=0, sticky="w", pady=4)
        self.ent_interview_id = ttk.Entry(form, width=18)
        self.ent_interview_id.grid(row=0, column=1, sticky="w", padx=6, pady=4)

        tk.Label(form, text="Ứng viên:*", font=FONT_BOLD, bg=BG_CARD, fg=TEXT_MAIN).grid(
            row=0, column=2, sticky="w", padx=(10, 0), pady=4)
        self.cbo_interview_candidate = ttk.Combobox(form, width=28, state="readonly")
        self.cbo_interview_candidate.grid(row=0, column=3, sticky="ew", padx=6, pady=4)

        tk.Label(form, text="Vòng phỏng vấn:*", font=FONT_BOLD, bg=BG_CARD, fg=TEXT_MAIN).grid(
            row=1, column=0, sticky="w", pady=4)
        self.cbo_interview_round = ttk.Combobox(form, values=[1, 2], width=10, state="readonly")
        self.cbo_interview_round.grid(row=1, column=1, sticky="w", padx=6, pady=4)
        self.cbo_interview_round.set(1)

        tk.Label(form, text="Ngày:*", font=FONT_BOLD, bg=BG_CARD, fg=TEXT_MAIN).grid(
            row=1, column=2, sticky="w", padx=(10, 0), pady=4)
        self.ent_interview_date = DateEntry(
            form, width=25, date_pattern="dd/MM/yyyy", mindate=datetime.today().date()
        )
        self.ent_interview_date.grid(row=1, column=3, sticky="w", padx=6, pady=4)

        tk.Label(form, text="Giờ:*", font=FONT_BOLD, bg=BG_CARD, fg=TEXT_MAIN).grid(
            row=2, column=0, sticky="w", pady=4)
        self.ent_interview_time = ttk.Entry(form, width=18)
        self.ent_interview_time.grid(row=2, column=1, sticky="w", padx=6, pady=4)
        self.ent_interview_time.insert(0, "09:00")

        tk.Label(form, text="Người phỏng vấn:*", font=FONT_BOLD, bg=BG_CARD, fg=TEXT_MAIN).grid(
            row=2, column=2, sticky="w", padx=(10, 0), pady=4)
        self.ent_interviewer = ttk.Entry(form, width=28)
        self.ent_interviewer.grid(row=2, column=3, sticky="ew", padx=6, pady=4)

        tk.Label(form, text="Kết quả:", font=FONT_BOLD, bg=BG_CARD, fg=TEXT_MAIN).grid(
            row=3, column=0, sticky="w", pady=4)
        self.cbo_interview_outcome = ttk.Combobox(
            form, values=list(Interview.OUTCOMES), width=18, state="readonly")
        self.cbo_interview_outcome.grid(row=3, column=1, sticky="w", padx=6, pady=4)
        self.cbo_interview_outcome.set("Chờ đánh giá")

        tk.Label(form, text="Điểm:", font=FONT_BOLD, bg=BG_CARD, fg=TEXT_MAIN).grid(
            row=3, column=2, sticky="w", padx=(10, 0), pady=4)
        self.ent_interview_score = ttk.Entry(form, width=28)
        self.ent_interview_score.grid(row=3, column=3, sticky="w", padx=6, pady=4)

        tk.Label(form, text="Ghi chú:", font=FONT_BOLD, bg=BG_CARD, fg=TEXT_MAIN).grid(
            row=4, column=0, sticky="w", pady=4)
        self.ent_interview_notes = ttk.Entry(form, width=28)
        self.ent_interview_notes.grid(row=4, column=1, columnspan=3, sticky="ew", padx=6, pady=4)

        btn_box = tk.Frame(form, bg=BG_CARD)
        btn_box.grid(row=5, column=0, columnspan=4, sticky="w", pady=(8, 0))
        ttk.Button(btn_box, text="Lưu lịch", style="Primary.TButton", command=self.save_interview).pack(
            side="left", padx=(0, 6))
        ttk.Button(btn_box, text="Làm mới form", command=self.clear_interview_form).pack(side="left", padx=4)
        self.btn_interview_delete = ttk.Button(
            btn_box, text="Xóa lịch", style="Danger.TButton", command=self.delete_interview
        )
        self.btn_interview_delete.pack(side="left", padx=4)
        if not self.can_edit:
            self.btn_interview_delete.config(state="disabled")

        table_frame = tk.LabelFrame(
            parent, text=" DANH SÁCH LỊCH PHỎNG VẤN ", font=FONT_BOLD,
            bg=BG_CARD, fg=TEXT_MAIN, padx=10, pady=8, relief="solid", bd=1,
        )
        table_frame.pack(fill="both", expand=True, padx=10, pady=(0, 8))
        columns = ("id", "candidate", "round", "date", "interviewer", "outcome", "score")
        self.interview_tree = ttk.Treeview(table_frame, columns=columns, show="headings",
                                           height=12, selectmode="browse")
        headings = [
            ("id", "Mã lịch"), ("candidate", "Ứng viên"),
            ("round", "Vòng"), ("date", "Ngày giờ"),
            ("interviewer", "Người phỏng vấn"), ("outcome", "Kết quả"),
            ("score", "Điểm"),
        ]
        for column, heading in headings:
            self.interview_tree.heading(column, text=heading)
        widths = [90, 140, 60, 150, 180, 130, 70]
        for column, width in zip(columns, widths):
            self.interview_tree.column(column, width=width, anchor="center" if column != "interviewer" else "w")

        scroll = ttk.Scrollbar(table_frame, orient="vertical", command=self.interview_tree.yview)
        self.interview_tree.configure(yscrollcommand=scroll.set)
        self.interview_tree.grid(row=0, column=0, sticky="nsew")
        scroll.grid(row=0, column=1, sticky="ns")
        table_frame.grid_rowconfigure(0, weight=1)
        table_frame.grid_columnconfigure(0, weight=1)
        self.interview_tree.bind("<<TreeviewSelect>>", self.on_interview_select)
        self.refresh_interview_list()

    def refresh_interview_list(self):
        candidate_options = [
            f"{candidate.person_id} - {candidate.full_name}"
            for candidate in self.recruitment_mgr.get_candidates()
        ]
        self.cbo_interview_candidate["values"] = candidate_options

        self.interview_tree.delete(*self.interview_tree.get_children())
        candidates = {
            candidate.person_id: candidate.full_name
            for candidate in self.recruitment_mgr.get_candidates()
        }
        for item in self.recruitment_mgr.get_interviews():
            self.interview_tree.insert("", "end", iid=item.interview_id, values=(
                item.interview_id,
                candidates.get(item.candidate_id, item.candidate_id),
                item.round_number,
                item.starts_at,
                item.interviewer,
                item.outcome,
                "" if item.score is None else item.score,
            ))

    def clear_interview_form(self):
        today = datetime.today().date()
        self._editing_interview_date = None
        self.ent_interview_id.config(state="normal")
        self.ent_interview_id.delete(0, "end")
        self.cbo_interview_candidate.set("")
        self.cbo_interview_round.set(1)
        self.ent_interview_date.config(mindate=today)
        self.ent_interview_date.set_date(today)
        self.ent_interview_time.delete(0, "end")
        self.ent_interview_time.insert(0, "09:00")
        self.ent_interviewer.delete(0, "end")
        self.cbo_interview_outcome.set("Chờ đánh giá")
        self.ent_interview_score.delete(0, "end")
        self.ent_interview_notes.delete(0, "end")
        if self.interview_tree.selection():
            self.interview_tree.selection_remove(self.interview_tree.selection())

    def on_interview_select(self, event):
        selected = self.interview_tree.selection()
        if not selected:
            return
        item = next((row for row in self.recruitment_mgr.get_interviews()
                     if row.interview_id == selected[0]), None)
        if item is None:
            return
        candidate = self.recruitment_mgr.get_candidate_by_id(item.candidate_id)
        self.ent_interview_id.config(state="normal")
        self.ent_interview_id.delete(0, "end")
        self.ent_interview_id.insert(0, item.interview_id)
        self.ent_interview_id.config(state="disabled")
        if candidate:
            self.cbo_interview_candidate.set(f"{candidate.person_id} - {candidate.full_name}")
        self.cbo_interview_round.set(item.round_number)
        date_text, time_text = item.starts_at.split(" ", 1)
        item_date = datetime.strptime(date_text, "%d/%m/%Y").date()
        today = datetime.today().date()
        self._editing_interview_date = item_date
        # Cho phép hiển thị ngày cũ nếu đang mở lại lịch trong quá khứ để chấm điểm
        self.ent_interview_date.config(mindate=min(item_date, today))
        self.ent_interview_date.set_date(item_date)
        self.ent_interview_time.delete(0, "end")
        self.ent_interview_time.insert(0, time_text)
        self.ent_interviewer.delete(0, "end")
        self.ent_interviewer.insert(0, item.interviewer)
        self.cbo_interview_outcome.set(item.outcome)
        self.ent_interview_score.delete(0, "end")
        if item.score is not None:
            self.ent_interview_score.insert(0, str(item.score))
        self.ent_interview_notes.delete(0, "end")
        self.ent_interview_notes.insert(0, item.notes)

    def save_interview(self):
        try:
            interview_id = self.ent_interview_id.get().strip()
            candidate_text = self.cbo_interview_candidate.get().strip()
            candidate_id = candidate_text.split(" - ", 1)[0] if candidate_text else ""
            round_number = int(self.cbo_interview_round.get())
            selected_date = self.ent_interview_date.get_date()
            today = datetime.today().date()
            is_unchanged_old_date = (
                self._editing_interview_date is not None
                and selected_date == self._editing_interview_date
            )
            if selected_date < today and not is_unchanged_old_date:
                raise ValueError("Ngày phỏng vấn phải từ ngày hôm nay trở đi.")
            date_text = selected_date.strftime("%d/%m/%Y")
            time_text = self.ent_interview_time.get().strip()
            starts_at = f"{date_text} {time_text}".strip()
            interviewer = self.ent_interviewer.get().strip()
            outcome = self.cbo_interview_outcome.get().strip()
            score_text = self.ent_interview_score.get().strip()
            score = float(score_text) if score_text else None
            notes = self.ent_interview_notes.get().strip()
            interview = Interview(
                interview_id, candidate_id, round_number, starts_at,
                interviewer, outcome, score, notes)
            self.recruitment_mgr.save_interview(interview)
            messagebox.showinfo("Thành công", "Đã lưu lịch phỏng vấn.")
            self.clear_interview_form()
            self.refresh_interview_list()
            self.tab_candidates.refresh_all()
        except (PermissionError, ValueError, TypeError) as error:
            messagebox.showerror("Lỗi dữ liệu", str(error))
        except Exception as error:
            messagebox.showerror("Lỗi hệ thống", f"Không thể lưu lịch phỏng vấn: {error}")

    def delete_interview(self):
        interview_id = self.ent_interview_id.get().strip()
        if not interview_id:
            messagebox.showwarning("Cảnh báo", "Vui lòng chọn một lịch để xóa.")
            return
        if not messagebox.askyesno("Xác nhận", f"Xóa lịch phỏng vấn '{interview_id}'?"):
            return
        try:
            self.recruitment_mgr.delete_interview(interview_id)
            messagebox.showinfo("Thành công", "Đã xóa lịch phỏng vấn.")
            self.clear_interview_form()
            self.refresh_interview_list()
            self.tab_candidates.refresh_all()
        except (PermissionError, ValueError) as error:
            messagebox.showerror("Không thể xóa", str(error))

    # ------------------------------------------------------------------ tab thống kê
    def _build_stats_tab(self):
        parent = self.tab_stats

        # Thanh tiêu đề & nút làm mới
        header = tk.Frame(parent, bg=BG_MAIN)
        header.pack(fill="x", padx=10, pady=(10, 4))
        self.lbl_stats_summary = tk.Label(
            header, text="Tổng quan quy trình & hiệu quả nguồn ứng viên",
            font=("Segoe UI", 10, "bold"), bg=BG_MAIN, fg=TEXT_MAIN,
        )
        self.lbl_stats_summary.pack(side="left")
        ttk.Button(header, text="Làm mới thống kê", command=self.refresh_statistics_tab).pack(side="right")

        # Khung nội dung chia 2 cột: Phễu bên trái, Nguồn ứng viên bên phải
        content = tk.Frame(parent, bg=BG_MAIN)
        content.pack(fill="both", expand=True, padx=10, pady=(4, 10))

        funnel_box = tk.LabelFrame(
            content, text=" BIỂU ĐỒ PHỄU TUYỂN DỤNG ", font=FONT_BOLD,
            bg=BG_CARD, fg=TEXT_MAIN, padx=10, pady=10, relief="solid", bd=1,
        )
        funnel_box.pack(side="left", fill="both", expand=True, padx=(0, 6))
        funnel_box.grid_rowconfigure(0, weight=1)
        funnel_box.grid_columnconfigure(0, weight=1)

        self.funnel_canvas = FunnelCanvas(
            funnel_box, on_stage_click=self.show_funnel_stage_detail, height=340
        )
        self.funnel_canvas.grid(row=0, column=0, sticky="nsew")

        source_box = tk.LabelFrame(
            content, text=" THỐNG KÊ NGUỒN ỨNG VIÊN & TỶ LỆ ĐẠT ", font=FONT_BOLD,
            bg=BG_CARD, fg=TEXT_MAIN, padx=10, pady=10, relief="solid", bd=1,
        )
        source_box.pack(side="right", fill="both", expand=True, padx=(6, 0))
        source_box.grid_rowconfigure(0, weight=1)
        source_box.grid_columnconfigure(0, weight=1)

        columns = ("source", "total", "passed", "rate")
        self.source_tree = ttk.Treeview(source_box, columns=columns, show="headings", height=12)
        for column, heading in (
            ("source", "Nguồn ứng viên"),
            ("total", "Tổng hồ sơ"),
            ("passed", "Đạt/Offer"),
            ("rate", "Tỷ lệ đạt"),
        ):
            self.source_tree.heading(column, text=heading)

        self.source_tree.column("source", width=180, anchor="w")
        self.source_tree.column("total", width=90, anchor="center")
        self.source_tree.column("passed", width=90, anchor="center")
        self.source_tree.column("rate", width=90, anchor="center")

        scroll_src = ttk.Scrollbar(source_box, orient="vertical", command=self.source_tree.yview)
        self.source_tree.configure(yscrollcommand=scroll_src.set)
        self.source_tree.grid(row=0, column=0, sticky="nsew")
        scroll_src.grid(row=0, column=1, sticky="ns")

        self.refresh_statistics_tab()

    def _build_funnel_stats(self):
        candidates = self.recruitment_mgr.get_candidates()
        total = len(candidates)
        pipeline = self.recruitment_mgr.get_pipeline_statistics()
        stages = [
            {
                "name": name,
                "cont": count,
                "percentage": round(count * 100 / total, 1) if total else 0.0,
            }
            for name, (_, count) in zip(FunnelCanvas.SEQUENTIAL_STAGES, pipeline)
        ]
        hired = pipeline[-1][1] if pipeline else 0
        rejected = sum(1 for c in candidates if c.status == Candidate.STATUS_LOAI)
        return {
            "total": total,
            "stages": stages,
            "hired_cont": hired,
            "rejected_cont": rejected,
            "hire_rate": round(hired * 100 / total, 1) if total else 0.0,
        }

    def _get_candidates_in_stage(self, stage_name):
        candidates = self.recruitment_mgr.get_candidates()
        interviews = self.recruitment_mgr.get_interviews()
        round_one = {x.candidate_id for x in interviews if x.round_number == 1}
        round_two = {x.candidate_id for x in interviews if x.round_number == 2}

        if stage_name == "Nộp hồ sơ":
            return candidates
        if stage_name == "Duyệt CV":
            return [c for c in candidates if c.status != Candidate.STATUS_NOP_HO_SO]
        if stage_name == "Phỏng vấn vòng 1":
            return [
                c for c in candidates
                if c.person_id in round_one or c.status in (
                    Candidate.STATUS_PV_VONG_1, Candidate.STATUS_PV_VONG_2, Candidate.STATUS_DAT_OFFER
                )
            ]
        if stage_name == "Phỏng vấn vòng 2":
            return [
                c for c in candidates
                if c.person_id in round_two or c.status in (
                    Candidate.STATUS_PV_VONG_2, Candidate.STATUS_DAT_OFFER
                )
            ]
        if stage_name == "Đạt/Offer":
            return [c for c in candidates if c.status == Candidate.STATUS_DAT_OFFER]
        if stage_name == "Loại":
            return [c for c in candidates if c.status == Candidate.STATUS_LOAI]
        return []

    def show_funnel_stage_detail(self, stage_name):
        """Mở cửa sổ xem danh sách ứng viên nằm trong ô phễu vừa bấm."""
        candidates = self._get_candidates_in_stage(stage_name)

        popup = tk.Toplevel(self)
        popup.title(f"Chi tiết phễu - {stage_name}")
        popup.configure(bg=BG_MAIN)
        popup.transient(self)
        set_app_icon(popup)

        popup_w = min(920, self.winfo_screenwidth() - 40)
        popup_h = min(450, self.winfo_screenheight() - 100)
        popup.update_idletasks()
        pos_x = max(0, (self.winfo_screenwidth() - popup_w) // 2)
        pos_y = max(0, (self.winfo_screenheight() - popup_h) // 2 - 20)
        popup.geometry(f"{popup_w}x{popup_h}+{pos_x}+{pos_y}")
        popup.minsize(760, 360)

        top = tk.Frame(popup, bg=BG_MAIN)
        top.pack(fill="x", padx=12, pady=(10, 6))
        tk.Label(
            top, text=f"Giai đoạn: {stage_name}  ({len(candidates)} ứng viên)",
            font=("Segoe UI", 11, "bold"), bg=BG_MAIN, fg=TEXT_MAIN,
        ).pack(side="left")

        box = tk.Frame(popup, bg=BG_CARD, bd=1, relief="solid")
        box.pack(fill="both", expand=True, padx=12, pady=(0, 8))
        box.grid_rowconfigure(0, weight=1)
        box.grid_columnconfigure(0, weight=1)

        columns = ("id", "name", "position", "status", "score", "phone", "source")
        tree = ttk.Treeview(box, columns=columns, show="headings", height=10)
        for col, text, width, anchor in (
            ("id", "Mã ID", 80, "center"),
            ("name", "Họ và tên", 180, "w"),
            ("position", "Vị trí", 100, "center"),
            ("status", "Trạng thái hiện tại", 150, "center"),
            ("score", "Điểm PV", 85, "center"),
            ("phone", "Số ĐT", 115, "center"),
            ("source", "Nguồn", 145, "w"),
        ):
            tree.heading(col, text=text)
            tree.column(col, width=width, anchor=anchor)

        for c in candidates:
            tree.insert("", "end", values=(
                c.person_id, c.full_name, c.position_id, c.status,
                f"{c.interview_score:.1f}", c.phone, c.source,
            ))

        scroll = ttk.Scrollbar(box, orient="vertical", command=tree.yview)
        tree.configure(yscrollcommand=scroll.set)
        tree.grid(row=0, column=0, sticky="nsew")
        scroll.grid(row=0, column=1, sticky="ns")

        footer = tk.Frame(popup, bg=BG_MAIN)
        footer.pack(fill="x", padx=12, pady=(0, 10))
        ttk.Button(footer, text="Đóng", command=popup.destroy).pack(side="right")

        popup.detail_tree = tree
        return popup

    def refresh_statistics_tab(self):
        stats = self._build_funnel_stats()
        self.funnel_canvas.set_statistics(stats)
        self.lbl_stats_summary.config(
            text=f"Tổng hồ sơ: {stats['total']}  |  Đạt/Offer: {stats['hired_cont']} ({stats['hire_rate']}%)  |  Đã loại: {stats['rejected_cont']}"
        )

        self.source_tree.delete(*self.source_tree.get_children())
        for source, values in self.recruitment_mgr.get_source_statistics().items():
            self.source_tree.insert("", "end", values=(
                source, values["total"], values["passed"], f"{values['rate']}%"
            ))

    # ------------------------------------------------------------------ tab crawl
    def _build_crawler_tab(self):
        parent = self.tab_crawler

        ctrl_frame = tk.LabelFrame(
            parent, text=" THÔNG SỐ CRAWL TIN TUYỂN DỤNG IT ", font=FONT_BOLD,
            bg=BG_CARD, fg=TEXT_MAIN, padx=12, pady=10, relief="solid", bd=1,
        )
        ctrl_frame.pack(fill="x", padx=10, pady=8)
        ctrl_frame.columnconfigure(3, weight=1)

        tk.Label(ctrl_frame, text="Từ khóa tìm kiếm:", font=FONT_BOLD,
                 bg=BG_CARD, fg=TEXT_MAIN).grid(row=0, column=0, sticky="w", pady=4)
        self.ent_crawl_kw = ttk.Entry(ctrl_frame, width=20)
        self.ent_crawl_kw.grid(row=0, column=1, sticky="w", padx=6, pady=4)
        self.ent_crawl_kw.insert(0, "python")
        self.ent_crawl_kw.bind("<Return>", lambda e: self.do_crawl_jobs())

        tk.Label(ctrl_frame, text="Nguồn API:", font=FONT_BOLD,
                 bg=BG_CARD, fg=TEXT_MAIN).grid(row=0, column=2, sticky="w", padx=(10, 0), pady=4)
        self.ent_crawl_url = ttk.Entry(ctrl_frame, width=40)
        self.ent_crawl_url.grid(row=0, column=3, sticky="ew", padx=6, pady=4)
        self.ent_crawl_url.insert(0, self.job_crawler.API_URL)

        self.btn_crawl = ttk.Button(
            ctrl_frame, text="Bắt đầu Crawl", style="Primary.TButton", command=self.do_crawl_jobs
        )
        self.btn_crawl.grid(row=0, column=4, padx=8, pady=4)

        self.lbl_crawl_status = tk.Label(
            ctrl_frame, text="Sẵn sàng thu thập dữ liệu việc làm IT.",
            font=FONT_MAIN, bg=BG_CARD, fg="#2563EB",
        )
        self.lbl_crawl_status.grid(row=1, column=0, columnspan=5, sticky="w", pady=(6, 0))

        res_frame = tk.LabelFrame(
            parent, text=" DANH SÁCH VIỆC LÀM IT ĐÃ THU THẬP ", font=FONT_BOLD,
            bg=BG_CARD, fg=TEXT_MAIN, padx=10, pady=8, relief="solid", bd=1,
        )
        res_frame.pack(fill="both", expand=True, padx=10, pady=(0, 8))

        columns = ("id", "title", "company", "location", "date", "url")
        self.crawl_tree = ttk.Treeview(res_frame, columns=columns, show="headings", height=12)

        self.crawl_tree.heading("id", text="Mã việc làm")
        self.crawl_tree.heading("title", text="Tiêu đề tuyển dụng")
        self.crawl_tree.heading("company", text="Công ty")
        self.crawl_tree.heading("location", text="Địa điểm")
        self.crawl_tree.heading("date", text="Ngày đăng")
        self.crawl_tree.heading("url", text="Liên kết")

        self.crawl_tree.column("id", width=90, anchor="center")
        self.crawl_tree.column("title", width=250, anchor="w")
        self.crawl_tree.column("company", width=170, anchor="w")
        self.crawl_tree.column("location", width=150, anchor="center")
        self.crawl_tree.column("date", width=90, anchor="center")
        self.crawl_tree.column("url", width=260, anchor="w")

        scroll_crawl = ttk.Scrollbar(res_frame, orient="vertical", command=self.crawl_tree.yview)
        self.crawl_tree.configure(yscrollcommand=scroll_crawl.set)

        self.crawl_tree.grid(row=0, column=0, sticky="nsew")
        scroll_crawl.grid(row=0, column=1, sticky="ns")

        res_frame.grid_rowconfigure(0, weight=1)
        res_frame.grid_columnconfigure(0, weight=1)

        self._load_existing_crawled_jobs()

    def _load_existing_crawled_jobs(self):
        try:
            saved = self.job_crawler.load_saved_crawled_jobs()
        except (ValueError, OSError) as e:
            self.lbl_crawl_status.config(text=f"Không đọc được dữ liệu đã lưu: {e}", fg="#DC2626")
            return
        if saved:
            self._display_crawled_jobs(saved)
            self.lbl_crawl_status.config(text=f"Đã nạp {len(saved)} tin đã lưu từ lần crawl trước.")

    def _display_crawled_jobs(self, jobs):
        self.crawl_tree.delete(*self.crawl_tree.get_children())
        for j in jobs:
            self.crawl_tree.insert("", "end", values=(
                j.get("job_id", "--"),
                j.get("title", "--"),
                j.get("company", "--"),
                j.get("location", "--"),
                j.get("published_date", "--"),
                j.get("url", "--"),
            ))

    def do_crawl_jobs(self):
        if str(self.btn_crawl.cget("state")) == "disabled":
            return
        kw = self.ent_crawl_kw.get().strip() or "python"
        url = self.ent_crawl_url.get().strip()
        if url == self.job_crawler.API_URL:
            url = ""
        url = url or None

        self.btn_crawl.config(state="disabled")
        self.lbl_crawl_status.config(text="Đang tải dữ liệu...", fg="#D97706")

        def worker():
            try:
                result = self.job_crawler.fetch_jobs(keyword=kw, source_url=url)
                self._crawl_queue.put(result)
            except Exception as ex:
                self._crawl_queue.put((False, [], f"Lỗi không xác định: {ex}"))

        threading.Thread(target=worker, daemon=True).start()
        self.after(100, self._poll_crawl_queue)

    def _poll_crawl_queue(self):
        try:
            success, jobs, message = self._crawl_queue.get_nowait()
        except queue.Empty:
            self.after(100, self._poll_crawl_queue)
            return

        self.btn_crawl.config(state="normal")
        if success:
            self._display_crawled_jobs(jobs)
            self.lbl_crawl_status.config(text=message, fg="#16A34A")
            messagebox.showinfo("Thu thập hoàn tất", message)
        else:
            self.lbl_crawl_status.config(text=message, fg="#DC2626")
            messagebox.showwarning("Cảnh báo mạng", message)

    # ------------------------------------------------------------------ chung
    def _build_status_bar(self):
        status_text = (f"Sẵn sàng | User: {self.current_user.username} | "
                       f"Role: {self.current_user.role} | Version 1.0.0")
        self.lbl_statusbar = tk.Label(
            self,
            text=status_text,
            bd=1,
            relief="flat",
            anchor="w",
            padx=12,
            pady=5,
            font=FONT_MAIN,
            bg="#E2E8F0",
            fg=TEXT_MAIN,
        )
        self.lbl_statusbar.pack(side="bottom", fill="x")

    def on_candidate_data_changed(self):
        # Đồng bộ lại tab Lịch phỏng vấn và tab Thống kê khi danh sách ứng viên thay đổi
        if hasattr(self, "interview_tree"):
            self.refresh_interview_list()
        if hasattr(self, "funnel_canvas") and hasattr(self, "source_tree"):
            self.refresh_statistics_tab()

    def do_logout(self):
        if not messagebox.askyesno("Đăng xuất", "Bạn có chắc chắn muốn đăng xuất khỏi hệ thống?"):
            return
        self.auth_service.logout()
        self.destroy()
        self.on_logout()
