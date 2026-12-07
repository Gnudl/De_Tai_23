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
        # Chi Admin duoc them / xoa ho so; Staff duoc xem, loc, cap nhat ho so (sang loc CV), xuat CSV va danh gia phong van
        self.can_edit = current_user.la_admin()
        self._tao_bo_cuc()
        self.lam_moi()

    def _tao_bo_cuc(self):
        # Tang tren: khung nhap lieu chiem tron chieu ngang
        top_container = tk.Frame(self, bg=BG_MAIN)
        top_container.pack(fill="x", padx=10, pady=(8, 4))

        self.form_frame = tk.LabelFrame(
            top_container, text=" THÔNG TIN ỨNG VIÊN ", font=FONT_BOLD,
            bg=BG_CARD, fg=TEXT_MAIN, padx=12, pady=8, relief="solid", bd=1,
        )
        self.form_frame.pack(fill="x")
        self._tao_form()

        # Tang duoi: the chi tiet ung vien (pack side="bottom" truoc bang de khong bi cat)
        bottom_container = tk.Frame(self, bg=BG_MAIN)
        bottom_container.pack(side="bottom", fill="x", padx=10, pady=(4, 8))
        self.candidate_card = CandidateCard(bottom_container)
        self.candidate_card.pack(fill="both", expand=True)

        # Tang giua: danh sach ung vien tich hop thanh tim kiem va bo loc
        list_container = tk.Frame(self, bg=BG_MAIN)
        list_container.pack(fill="both", expand=True, padx=10, pady=4)
        self.table_frame = tk.LabelFrame(
            list_container, text=" DANH SÁCH ỨNG VIÊN TUYỂN DỤNG ", font=FONT_BOLD,
            bg=BG_CARD, fg=TEXT_MAIN, padx=10, pady=8, relief="solid", bd=1,
        )
        self.table_frame.pack(fill="both", expand=True)
        self._tao_bang()

    def _tao_form(self):
        f = self.form_frame
        for col in (1, 3, 5):
            f.columnconfigure(col, weight=1)
        pad = dict(pady=3)

        # Hang 0: Ma ung vien | Ho va ten | Email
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

        # Hang 1: So DT | So CCCD | Vi tri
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

        # Hang 2: Kinh nghiem | Vong/Trang thai | Diem PV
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

        # Hang 3: Nguon ung vien (trai) + Nut tac vu (phai)
        tk.Label(f, text="Nguồn ứng viên:", font=FONT_BOLD, bg=BG_CARD, fg=TEXT_MAIN).grid(
            row=3, column=0, sticky="w", pady=(8, 0))
        self.cbo_source = ttk.Combobox(f, values=SOURCE_OPTIONS, width=16)
        self.cbo_source.grid(row=3, column=1, sticky="ew", padx=(6, 12), pady=(8, 0))
        self.cbo_source.set("Khác")

        btn_box = tk.Frame(f, bg=BG_CARD)
        btn_box.grid(row=3, column=2, columnspan=4, sticky="w", pady=(8, 0))
        self.btn_add = ttk.Button(btn_box, text="Thêm", style="Primary.TButton", command=self.khi_them)
        self.btn_add.pack(side="left", padx=(0, 6))
        self.btn_update = ttk.Button(btn_box, text="Cập nhật", command=self.khi_sua)
        self.btn_update.pack(side="left", padx=4)
        self.btn_delete = ttk.Button(btn_box, text="Xóa", style="Danger.TButton", command=self.khi_xoa)
        self.btn_delete.pack(side="left", padx=4)
        self.btn_clear = ttk.Button(btn_box, text="Làm mới form", command=self.lam_moi_form)
        self.btn_clear.pack(side="left", padx=4)

        if not self.can_edit:
            for btn in (self.btn_add, self.btn_delete):
                btn.config(state="disabled")

    def _tao_bang(self):
        f = self.table_frame

        # Thanh cong cu tim kiem va bo loc gop ngay dau khung danh sach
        toolbar = tk.Frame(f, bg=BG_CARD)
        toolbar.grid(row=0, column=0, columnspan=2, sticky="ew", pady=(0, 8))

        tk.Label(toolbar, text="Tìm nhanh:", font=FONT_BOLD, bg=BG_CARD, fg=TEXT_MAIN).pack(side="left")
        self.ent_search = ttk.Entry(toolbar, width=22)
        self.ent_search.pack(side="left", padx=(6, 12))
        self.ent_search.bind("<KeyRelease>", self._khi_go_tim)
        self.ent_search.bind("<Return>", lambda e: self.khi_tim())

        tk.Label(toolbar, text="Vị trí:", font=FONT_BOLD, bg=BG_CARD, fg=TEXT_MAIN).pack(side="left")
        self.cbo_filter_pos = ttk.Combobox(toolbar, width=13, state="readonly")
        self.cbo_filter_pos.pack(side="left", padx=(6, 12))
        self.cbo_filter_pos.bind("<<ComboboxSelected>>", lambda e: self.khi_loc())

        tk.Label(toolbar, text="Trạng thái:", font=FONT_BOLD, bg=BG_CARD, fg=TEXT_MAIN).pack(side="left")
        status_options = [ALL_OPTION] + Candidate.VALID_STATUSES
        self.cbo_filter_status = ttk.Combobox(toolbar, values=status_options, width=16, state="readonly")
        self.cbo_filter_status.pack(side="left", padx=(6, 10))
        self.cbo_filter_status.set(ALL_OPTION)
        self.cbo_filter_status.bind("<<ComboboxSelected>>", lambda e: self.khi_loc())

        ttk.Button(toolbar, text="Đặt lại", command=self.dat_lai_loc).pack(side="left", padx=4)

        ttk.Button(toolbar, text="Xuất CSV", command=self.xuat_csv).pack(side="right", padx=(6, 0))
        self.lbl_count = tk.Label(
            toolbar, text="Hiển thị 0 / 0 ứng viên", font=FONT_MAIN, bg=BG_CARD, fg=TEXT_SUB
        )
        self.lbl_count.pack(side="right", padx=(8, 8))

        # Bang du lieu Treeview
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
        self.tree.bind("<<TreeviewSelect>>", self.khi_chon_uv)

    # Xu ly du lieu
    def cap_nhat_ds_vi_tri(self):
        job_ids = [j.position_id for j in self.recruitment_mgr.lay_ds_vi_tri()]

        self.cbo_position["values"] = job_ids
        if self.cbo_position.get() not in job_ids:
            self.cbo_position.set(job_ids[0] if job_ids else "")

        self.cbo_filter_pos["values"] = [ALL_OPTION] + job_ids
        if self.cbo_filter_pos.get() not in [ALL_OPTION] + job_ids:
            self.cbo_filter_pos.set(ALL_OPTION)

    def nap_bang_uv(self, candidates, total_count=None):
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
            total_count = len(self.recruitment_mgr.lay_ds_uv())
        self.lbl_count.config(text=f"Hiển thị {len(candidates)} / {total_count} ứng viên")

    def _loc_hien_tai(self):
        kw = self.ent_search.get().strip()
        pos = self.cbo_filter_pos.get().strip()
        status = self.cbo_filter_status.get().strip()
        return self.recruitment_mgr.truy_van_uv(
            keyword=kw,
            position_id=pos if pos and pos != ALL_OPTION else None,
            status=status if status and status != ALL_OPTION else None,
        )

    def lam_moi(self):
        self.cap_nhat_ds_vi_tri()
        total = len(self.recruitment_mgr.lay_ds_uv())
        self.nap_bang_uv(self._loc_hien_tai(), total_count=total)

        if self.selected_candidate_id:
            curr = self.recruitment_mgr.tim_uv_theo_ma(self.selected_candidate_id)
            if curr:
                self.candidate_card.cap_nhat_uv(curr)
            else:
                self.lam_moi_form()

        if self.on_data_changed:
            self.on_data_changed()

    # Xu ly form
    def khi_chon_uv(self, event):
        selected_items = self.tree.selection()
        if not selected_items:
            return

        candidate = self.recruitment_mgr.tim_uv_theo_ma(selected_items[0])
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
        self.candidate_card.cap_nhat_uv(candidate)

    def lam_moi_form(self):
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

        self.candidate_card.xoa_trang()

    def _doc_form_uv(self):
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

    # Xu ly cac nut tac vu
    def khi_them(self):
        if self.selected_candidate_id:
            messagebox.showwarning(
                "Cảnh báo",
                "Đang chọn một ứng viên có sẵn.\nHãy bấm 'Làm mới form' trước khi thêm ứng viên mới.")
            return
        try:
            candidate = self._doc_form_uv()
            self.recruitment_mgr.them_uv(candidate)
            messagebox.showinfo("Thành công", f"Đã thêm mới ứng viên '{candidate.full_name}' thành công.")
            self.lam_moi_form()
            self.lam_moi()
        except PermissionError as perm_err:
            messagebox.showerror("Không có quyền", str(perm_err))
        except (ValueError, TypeError) as val_err:
            messagebox.showerror("Lỗi dữ liệu", str(val_err))
        except Exception as err:
            messagebox.showerror("Lỗi hệ thống", f"Không thể thêm ứng viên: {err}")

    def khi_sua(self):
        if not self.selected_candidate_id:
            messagebox.showwarning("Cảnh báo", "Vui lòng chọn một ứng viên trong danh sách để cập nhật.")
            return
        try:
            self.ent_id.config(state="normal")
            try:
                candidate = self._doc_form_uv()
            finally:
                self.ent_id.config(state="disabled")

            self.recruitment_mgr.sua_uv(candidate)
            messagebox.showinfo("Thành công", f"Đã cập nhật ứng viên '{candidate.full_name}' thành công.")
            self.lam_moi()
        except PermissionError as perm_err:
            messagebox.showerror("Không có quyền", str(perm_err))
        except (ValueError, TypeError) as val_err:
            messagebox.showerror("Lỗi dữ liệu", str(val_err))
        except Exception as err:
            messagebox.showerror("Lỗi hệ thống", f"Không thể cập nhật ứng viên: {err}")

    def khi_xoa(self):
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
            self.recruitment_mgr.xoa_uv(self.selected_candidate_id, current_user=self.current_user)
            messagebox.showinfo("Thành công", f"Đã xóa ứng viên '{self.selected_candidate_id}' thành công.")
            self.lam_moi_form()
            self.lam_moi()
        except PermissionError as perm_err:
            messagebox.showerror("Không có quyền", str(perm_err))
        except ValueError as val_err:
            messagebox.showerror("Lỗi dữ liệu", str(val_err))
        except Exception as err:
            messagebox.showerror("Lỗi hệ thống", f"Không thể xóa ứng viên: {err}")

    def _khi_go_tim(self, event=None):
        self.khi_tim()

    def khi_tim(self):
        try:
            total = len(self.recruitment_mgr.lay_ds_uv())
            self.nap_bang_uv(self._loc_hien_tai(), total_count=total)
        except Exception as err:
            messagebox.showerror("Lỗi tìm kiếm", str(err))

    def khi_loc(self):
        self.khi_tim()

    def dat_lai_loc(self):
        self.ent_search.delete(0, "end")
        self.cbo_filter_pos.set(ALL_OPTION)
        self.cbo_filter_status.set(ALL_OPTION)
        all_candidates = self.recruitment_mgr.lay_ds_uv()
        self.nap_bang_uv(all_candidates, total_count=len(all_candidates))

    def xuat_csv(self):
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
                c = self.recruitment_mgr.tim_uv_theo_ma(item_id)
                if c:
                    selected_candidates.append(c)

            self.recruitment_mgr.xuat_csv(filepath, selected_candidates)
            messagebox.showinfo("Thành công",
                                f"Xuất báo cáo thành công ({len(selected_candidates)} ứng viên).\n"
                                f"File đã lưu tại: {filepath}")
        except Exception as e:
            messagebox.showerror("Lỗi xuất file", f"Không thể xuất file CSV: {e}")
