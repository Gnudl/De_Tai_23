import tkinter as tk
from tkinter import ttk, messagebox, filedialog

from models.candidate import Candidate
from giaodienTkinter.custom_widgets import (
    BG_CARD,
    BG_MAIN,
    FONT_BOLD,
    FONT_MAIN,
    TEXT_MAIN,
    TEXT_SUB,
    CandidateCard,
)

ALL_OPTION = "Tất cả"
SOURCE_OPTIONS = ["Website công ty", "Mạng xã hội", "Giới thiệu", "Ngày hội việc làm", "Khác"]


class CandidateView(tk.Frame):
    def __init__(self, parent, recruitment_mgr, current_user,
                 on_data_changed=None, *args, **kwargs):
        kwargs.setdefault("bg", BG_MAIN)
        super().__init__(parent, *args, **kwargs)
        self.recruitment_mgr = recruitment_mgr
        self.current_user = current_user
        self.on_data_changed = on_data_changed
        self.selected_candidate_id = None
        # Chỉ Admin được thêm / sửa / xóa hồ sơ; Staff xem, lọc, xuất CSV và đánh giá ở tab Lịch phỏng vấn
        self.can_edit = current_user.is_admin()
        self._build_layout()
        self.refresh_all()

    def _build_layout(self):
        # Tầng trên: khung nhập liệu chiếm trọn chiều ngang (gọn 3 hàng ô nhập)
        top_container = tk.Frame(self, bg=BG_MAIN)
        top_container.pack(fill="x", padx=10, pady=(8, 4))

        self.form_frame = tk.LabelFrame(
            top_container, text=" THÔNG TIN ỨNG VIÊN ", font=FONT_BOLD,
            bg=BG_CARD, fg=TEXT_MAIN, padx=12, pady=8, relief="solid", bd=1,
        )
        self.form_frame.pack(fill="x")
        self._build_form_grid()

        # Tầng dưới: thẻ chi tiết ứng viên (pack side="bottom" trước bảng để không bị cắt)
        bottom_container = tk.Frame(self, bg=BG_MAIN)
        bottom_container.pack(side="bottom", fill="x", padx=10, pady=(4, 8))
        self.candidate_card = CandidateCard(bottom_container)
        self.candidate_card.pack(fill="both", expand=True)

        # Tầng giữa: danh sách ứng viên tích hợp thanh tìm kiếm và bộ lọc
        list_container = tk.Frame(self, bg=BG_MAIN)
        list_container.pack(fill="both", expand=True, padx=10, pady=4)
        self.table_frame = tk.LabelFrame(
            list_container, text=" DANH SÁCH ỨNG VIÊN TUYỂN DỤNG ", font=FONT_BOLD,
            bg=BG_CARD, fg=TEXT_MAIN, padx=10, pady=8, relief="solid", bd=1,
        )
        self.table_frame.pack(fill="both", expand=True)
        self._build_table_grid()

    def _build_form_grid(self):
        f = self.form_frame
        for col in (1, 3, 5):
            f.columnconfigure(col, weight=1)
        pad = dict(pady=3)

        # Hàng 0: Mã ứng viên | Họ và tên | Email
        tk.Label(f, text="Mã ứng viên:*", font=FONT_BOLD, bg=BG_CARD, fg=TEXT_MAIN).grid(
            row=0, column=0, sticky="w", **pad)
        self.ent_id = ttk.Entry(f, width=16)
        self.ent_id.grid(row=0, column=1, sticky="ew", padx=(6, 12), **pad)

        tk.Label(f, text="Họ và tên:*", font=FONT_BOLD, bg=BG_CARD, fg=TEXT_MAIN).grid(
            row=0, column=2, sticky="w", **pad)
        self.ent_name = ttk.Entry(f, width=20)
        self.ent_name.grid(row=0, column=3, sticky="ew", padx=(6, 12), **pad)

        tk.Label(f, text="Email:*", font=FONT_BOLD, bg=BG_CARD, fg=TEXT_MAIN).grid(
            row=0, column=4, sticky="w", **pad)
        self.ent_email = ttk.Entry(f, width=20)
        self.ent_email.grid(row=0, column=5, sticky="ew", padx=(6, 0), **pad)

        # Hàng 1: Số ĐT | Số CCCD | Vị trí
        tk.Label(f, text="Số ĐT:*", font=FONT_BOLD, bg=BG_CARD, fg=TEXT_MAIN).grid(
            row=1, column=0, sticky="w", **pad)
        self.ent_phone = ttk.Entry(f, width=16)
        self.ent_phone.grid(row=1, column=1, sticky="ew", padx=(6, 12), **pad)

        tk.Label(f, text="Số CCCD:*", font=FONT_BOLD, bg=BG_CARD, fg=TEXT_MAIN).grid(
            row=1, column=2, sticky="w", **pad)
        self.ent_cccd = ttk.Entry(f, width=18)
        self.ent_cccd.grid(row=1, column=3, sticky="ew", padx=(6, 12), **pad)

        tk.Label(f, text="Vị trí:*", font=FONT_BOLD, bg=BG_CARD, fg=TEXT_MAIN).grid(
            row=1, column=4, sticky="w", **pad)
        self.cbo_position = ttk.Combobox(f, width=18, state="readonly")
        self.cbo_position.grid(row=1, column=5, sticky="ew", padx=(6, 0), **pad)

        # Hàng 2: Kinh nghiệm | Vòng/Trạng thái | Điểm PV
        tk.Label(f, text="Kinh nghiệm:", font=FONT_BOLD, bg=BG_CARD, fg=TEXT_MAIN).grid(
            row=2, column=0, sticky="w", **pad)
        self.ent_exp = ttk.Entry(f, width=16)
        self.ent_exp.grid(row=2, column=1, sticky="ew", padx=(6, 12), **pad)

        tk.Label(f, text="Vòng/Trạng thái:", font=FONT_BOLD, bg=BG_CARD, fg=TEXT_MAIN).grid(
            row=2, column=2, sticky="w", **pad)
        self.cbo_status = ttk.Combobox(f, values=Candidate.VALID_STATUSES, width=18, state="readonly")
        self.cbo_status.grid(row=2, column=3, sticky="ew", padx=(6, 12), **pad)
        self.cbo_status.set(Candidate.STATUS_NOP_HO_SO)

        tk.Label(f, text="Điểm PV:", font=FONT_BOLD, bg=BG_CARD, fg=TEXT_MAIN).grid(
            row=2, column=4, sticky="w", **pad)
        self.ent_score = ttk.Entry(f, width=18)
        self.ent_score.grid(row=2, column=5, sticky="ew", padx=(6, 0), **pad)
        self.ent_score.insert(0, "0")

        # Hàng 3: Nguồn ứng viên (trái) + Nút tác vụ (phải)
        tk.Label(f, text="Nguồn ứng viên:", font=FONT_BOLD, bg=BG_CARD, fg=TEXT_MAIN).grid(
            row=3, column=0, sticky="w", pady=(8, 0))
        self.cbo_source = ttk.Combobox(f, values=SOURCE_OPTIONS, width=16)
        self.cbo_source.grid(row=3, column=1, sticky="ew", padx=(6, 12), pady=(8, 0))
        self.cbo_source.set("Khác")

        btn_box = tk.Frame(f, bg=BG_CARD)
        btn_box.grid(row=3, column=2, columnspan=4, sticky="w", pady=(8, 0))
        self.btn_add = ttk.Button(btn_box, text="Thêm", style="Primary.TButton", command=self.on_btn_add_click)
        self.btn_add.pack(side="left", padx=(0, 6))
        self.btn_update = ttk.Button(btn_box, text="Cập nhật", command=self.on_btn_update_click)
        self.btn_update.pack(side="left", padx=4)
        self.btn_delete = ttk.Button(btn_box, text="Xóa", style="Danger.TButton", command=self.on_btn_delete_click)
        self.btn_delete.pack(side="left", padx=4)
        self.btn_clear = ttk.Button(btn_box, text="Làm mới form", command=self.clear_form)
        self.btn_clear.pack(side="left", padx=4)

        if not self.can_edit:
            for btn in (self.btn_add, self.btn_update, self.btn_delete):
                btn.config(state="disabled")

    def _build_table_grid(self):
        f = self.table_frame

        # Thanh công cụ tìm kiếm & bộ lọc gộp ngay đầu khung danh sách
        toolbar = tk.Frame(f, bg=BG_CARD)
        toolbar.grid(row=0, column=0, columnspan=2, sticky="ew", pady=(0, 8))

        tk.Label(toolbar, text="Tìm nhanh:", font=FONT_BOLD, bg=BG_CARD, fg=TEXT_MAIN).pack(side="left")
        self.ent_search = ttk.Entry(toolbar, width=22)
        self.ent_search.pack(side="left", padx=(6, 12))
        self.ent_search.bind("<KeyRelease>", self._on_live_search)
        self.ent_search.bind("<Return>", lambda e: self.on_btn_search_click())

        tk.Label(toolbar, text="Vị trí:", font=FONT_BOLD, bg=BG_CARD, fg=TEXT_MAIN).pack(side="left")
        self.cbo_filter_pos = ttk.Combobox(toolbar, width=13, state="readonly")
        self.cbo_filter_pos.pack(side="left", padx=(6, 12))
        self.cbo_filter_pos.bind("<<ComboboxSelected>>", lambda e: self.on_btn_filter_click())

        tk.Label(toolbar, text="Trạng thái:", font=FONT_BOLD, bg=BG_CARD, fg=TEXT_MAIN).pack(side="left")
        status_options = [ALL_OPTION] + Candidate.VALID_STATUSES
        self.cbo_filter_status = ttk.Combobox(toolbar, values=status_options, width=16, state="readonly")
        self.cbo_filter_status.pack(side="left", padx=(6, 10))
        self.cbo_filter_status.set(ALL_OPTION)
        self.cbo_filter_status.bind("<<ComboboxSelected>>", lambda e: self.on_btn_filter_click())

        ttk.Button(toolbar, text="Đặt lại", command=self.reset_filter).pack(side="left", padx=4)

        ttk.Button(toolbar, text="Xuất CSV", command=self.export_csv).pack(side="right", padx=(6, 0))
        self.lbl_count = tk.Label(
            toolbar, text="Hiển thị 0 / 0 ứng viên", font=FONT_MAIN, bg=BG_CARD, fg=TEXT_SUB
        )
        self.lbl_count.pack(side="right", padx=(8, 8))

        # Bảng dữ liệu Treeview
        columns = ("id", "name", "cccd", "email", "phone", "position", "exp", "score", "status")
        self.tree = ttk.Treeview(f, columns=columns, show="headings", height=11, selectmode="browse")

        self.tree.heading("id", text="Mã ID")
        self.tree.heading("name", text="Họ và tên")
        self.tree.heading("cccd", text="Số CCCD")
        self.tree.heading("email", text="Email")
        self.tree.heading("phone", text="Số điện thoại")
        self.tree.heading("position", text="Vị trí")
        self.tree.heading("exp", text="Kinh nghiệm")
        self.tree.heading("score", text="Điểm PV")
        self.tree.heading("status", text="Trạng thái / Vòng")

        self.tree.column("id", width=65, anchor="center")
        self.tree.column("name", width=150, anchor="w")
        self.tree.column("cccd", width=110, anchor="center")
        self.tree.column("email", width=165, anchor="w")
        self.tree.column("phone", width=100, anchor="center")
        self.tree.column("position", width=85, anchor="center")
        self.tree.column("exp", width=85, anchor="center")
        self.tree.column("score", width=70, anchor="center")
        self.tree.column("status", width=130, anchor="center")

        self.tree.tag_configure("tag_offer", background="#DCFCE7", foreground="#166534")
        self.tree.tag_configure("tag_loai", background="#FEE2E2", foreground="#991B1B")
        self.tree.tag_configure("tag_interview", background="#FEF3C7", foreground="#92400E")

        scrollbar = ttk.Scrollbar(f, orient="vertical", command=self.tree.yview)
        self.tree.configure(yscrollcommand=scrollbar.set)
        self.tree.grid(row=1, column=0, sticky="nsew")
        scrollbar.grid(row=1, column=1, sticky="ns")
        f.grid_rowconfigure(1, weight=1)
        f.grid_columnconfigure(0, weight=1)
        self.tree.bind("<<TreeviewSelect>>", self.on_tree_select)

    # ------------------------------------------------------------------ dữ liệu
    def refresh_positions(self):
        job_ids = [j.position_id for j in self.recruitment_mgr.get_jobs()]

        self.cbo_position["values"] = job_ids
        if self.cbo_position.get() not in job_ids:
            self.cbo_position.set(job_ids[0] if job_ids else "")

        self.cbo_filter_pos["values"] = [ALL_OPTION] + job_ids
        if self.cbo_filter_pos.get() not in [ALL_OPTION] + job_ids:
            self.cbo_filter_pos.set(ALL_OPTION)

    def load_candidates_to_tree(self, candidates, total_count=None):
        self.tree.delete(*self.tree.get_children())

        for c in candidates:
            tag = ""
            if c.status == Candidate.STATUS_DAT_OFFER:
                tag = "tag_offer"
            elif c.status == Candidate.STATUS_LOAI:
                tag = "tag_loai"
            elif c.status in (Candidate.STATUS_PV_VONG_1, Candidate.STATUS_PV_VONG_2):
                tag = "tag_interview"

            self.tree.insert("", "end", iid=c.person_id, values=(
                c.person_id,
                c.full_name,
                c.cccd,
                c.email,
                c.phone,
                c.position_id,
                f"{c.experience_years:g} năm",
                f"{c.interview_score:.1f}",
                c.status,
            ), tags=(tag,) if tag else ())

        if total_count is None:
            total_count = len(self.recruitment_mgr.get_candidates())
        self.lbl_count.config(text=f"Hiển thị {len(candidates)} / {total_count} ứng viên")

    def _query_with_current_filters(self):
        kw = self.ent_search.get().strip()
        pos = self.cbo_filter_pos.get().strip()
        status = self.cbo_filter_status.get().strip()
        return self.recruitment_mgr.query_candidates(
            keyword=kw,
            position_id=pos if pos and pos != ALL_OPTION else None,
            status=status if status and status != ALL_OPTION else None,
        )

    def refresh_all(self):
        self.refresh_positions()
        total = len(self.recruitment_mgr.get_candidates())
        self.load_candidates_to_tree(self._query_with_current_filters(), total_count=total)

        if self.selected_candidate_id:
            curr = self.recruitment_mgr.get_candidate_by_id(self.selected_candidate_id)
            if curr:
                self.candidate_card.update_candidate(curr)
            else:
                self.clear_form()

        if self.on_data_changed:
            self.on_data_changed()

    # ------------------------------------------------------------------ form
    def on_tree_select(self, event):
        selected_items = self.tree.selection()
        if not selected_items:
            return

        candidate = self.recruitment_mgr.get_candidate_by_id(selected_items[0])
        if not candidate:
            return

        self.selected_candidate_id = candidate.person_id

        self.ent_id.config(state="normal")
        self.ent_id.delete(0, "end")
        self.ent_id.insert(0, candidate.person_id)
        self.ent_id.config(state="disabled")

        self.ent_name.delete(0, "end")
        self.ent_name.insert(0, candidate.full_name)

        self.ent_email.delete(0, "end")
        self.ent_email.insert(0, candidate.email)

        self.ent_phone.delete(0, "end")
        self.ent_phone.insert(0, candidate.phone)

        self.ent_cccd.delete(0, "end")
        self.ent_cccd.insert(0, candidate.cccd)

        self.cbo_position.set(candidate.position_id)

        self.ent_exp.delete(0, "end")
        self.ent_exp.insert(0, f"{candidate.experience_years:g}")

        self.cbo_status.set(candidate.status)

        self.ent_score.delete(0, "end")
        self.ent_score.insert(0, f"{candidate.interview_score:g}")

        self.cbo_source.set(candidate.source)
        self.candidate_card.update_candidate(candidate)

    def clear_form(self):
        self.selected_candidate_id = None
        self.ent_id.config(state="normal")
        self.ent_id.delete(0, "end")
        self.ent_name.delete(0, "end")
        self.ent_email.delete(0, "end")
        self.ent_phone.delete(0, "end")
        self.ent_cccd.delete(0, "end")
        self.ent_exp.delete(0, "end")
        self.ent_score.delete(0, "end")
        self.ent_score.insert(0, "0")
        self.cbo_status.set(Candidate.STATUS_NOP_HO_SO)
        self.cbo_source.set("Khác")

        if self.tree.selection():
            self.tree.selection_remove(self.tree.selection())

        self.candidate_card.clear()

    def _read_candidate_from_form(self):
        c_id = self.ent_id.get().strip()
        name = self.ent_name.get().strip()
        email = self.ent_email.get().strip()
        phone = self.ent_phone.get().strip()
        cccd = self.ent_cccd.get().strip()
        pos = self.cbo_position.get().strip()
        exp_str = self.ent_exp.get().strip() or "0"
        score_str = self.ent_score.get().strip() or "0"
        status = self.cbo_status.get().strip()
        source = self.cbo_source.get().strip() or "Khác"

        if not c_id:
            raise ValueError("Vui lòng nhập Mã ứng viên.")
        if not name:
            raise ValueError("Vui lòng nhập Họ và tên ứng viên.")
        if not cccd:
            raise ValueError("Vui lòng nhập Số CCCD.")
        if not pos:
            raise ValueError("Vui lòng chọn Vị trí ứng tuyển.")

        try:
            exp = float(exp_str)
        except ValueError:
            raise ValueError("Kinh nghiệm phải là một con số.")

        try:
            score = float(score_str)
        except ValueError:
            raise ValueError("Điểm phỏng vấn phải là một con số.")

        return Candidate(
            person_id=c_id,
            full_name=name,
            email=email,
            phone=phone,
            position_id=pos,
            experience_years=exp,
            status=status,
            interview_score=score,
            source=source,
            cccd=cccd,
        )

    # ------------------------------------------------------------------ thao tác
    def on_btn_add_click(self):
        if self.selected_candidate_id:
            messagebox.showwarning(
                "Cảnh báo",
                "Đang chọn một ứng viên có sẵn.\nHãy bấm 'Làm mới form' trước khi thêm ứng viên mới.")
            return
        try:
            candidate = self._read_candidate_from_form()
            self.recruitment_mgr.create_candidate(candidate)
            messagebox.showinfo("Thành công", f"Đã thêm mới ứng viên '{candidate.full_name}' thành công.")
            self.clear_form()
            self.refresh_all()
        except PermissionError as perm_err:
            messagebox.showerror("Không có quyền", str(perm_err))
        except (ValueError, TypeError) as val_err:
            messagebox.showerror("Lỗi dữ liệu", str(val_err))
        except Exception as err:
            messagebox.showerror("Lỗi hệ thống", f"Không thể thêm ứng viên: {err}")

    def on_btn_update_click(self):
        if not self.selected_candidate_id:
            messagebox.showwarning("Cảnh báo", "Vui lòng chọn một ứng viên trong danh sách để cập nhật.")
            return
        try:
            self.ent_id.config(state="normal")
            try:
                candidate = self._read_candidate_from_form()
            finally:
                self.ent_id.config(state="disabled")

            self.recruitment_mgr.update_candidate(candidate)
            messagebox.showinfo("Thành công", f"Đã cập nhật ứng viên '{candidate.full_name}' thành công.")
            self.refresh_all()
        except PermissionError as perm_err:
            messagebox.showerror("Không có quyền", str(perm_err))
        except (ValueError, TypeError) as val_err:
            messagebox.showerror("Lỗi dữ liệu", str(val_err))
        except Exception as err:
            messagebox.showerror("Lỗi hệ thống", f"Không thể cập nhật ứng viên: {err}")

    def on_btn_delete_click(self):
        if not self.selected_candidate_id:
            messagebox.showwarning("Cảnh báo", "Vui lòng chọn một ứng viên trong danh sách để xóa.")
            return

        confirm = messagebox.askyesno(
            "Xác nhận xóa",
            f"Bạn có chắc chắn muốn xóa ứng viên có mã '{self.selected_candidate_id}' không?",
        )
        if not confirm:
            return

        try:
            self.recruitment_mgr.delete_candidate(self.selected_candidate_id, current_user=self.current_user)
            messagebox.showinfo("Thành công", f"Đã xóa ứng viên '{self.selected_candidate_id}' thành công.")
            self.clear_form()
            self.refresh_all()
        except PermissionError as perm_err:
            messagebox.showerror("Không có quyền", str(perm_err))
        except ValueError as val_err:
            messagebox.showerror("Lỗi dữ liệu", str(val_err))
        except Exception as err:
            messagebox.showerror("Lỗi hệ thống", f"Không thể xóa ứng viên: {err}")

    def _on_live_search(self, event=None):
        self.on_btn_search_click()

    def on_btn_search_click(self):
        try:
            total = len(self.recruitment_mgr.get_candidates())
            self.load_candidates_to_tree(self._query_with_current_filters(), total_count=total)
        except Exception as err:
            messagebox.showerror("Lỗi tìm kiếm", str(err))

    def on_btn_filter_click(self):
        self.on_btn_search_click()

    def reset_filter(self):
        self.ent_search.delete(0, "end")
        self.cbo_filter_pos.set(ALL_OPTION)
        self.cbo_filter_status.set(ALL_OPTION)
        all_candidates = self.recruitment_mgr.get_candidates()
        self.load_candidates_to_tree(all_candidates, total_count=len(all_candidates))

    def export_csv(self):
        filepath = filedialog.asksaveasfilename(
            defaultextension=".csv",
            filetypes=[("CSV file (*.csv)", "*.csv"), ("All files", "*.*")],
            title="Lưu danh sách ứng viên ra file CSV",
            initialfile="danh_sach_ung_vien.csv",
        )
        if not filepath:
            return

        try:
            selected_candidates = []
            for item_id in self.tree.get_children():
                c = self.recruitment_mgr.get_candidate_by_id(item_id)
                if c:
                    selected_candidates.append(c)

            self.recruitment_mgr.export_candidates_to_csv(filepath, selected_candidates)
            messagebox.showinfo("Thành công",
                                f"Xuất báo cáo thành công ({len(selected_candidates)} ứng viên).\n"
                                f"File đã lưu tại: {filepath}")
        except Exception as e:
            messagebox.showerror("Lỗi xuất file", f"Không thể xuất file CSV: {e}")
