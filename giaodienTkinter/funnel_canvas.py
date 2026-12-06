# Hinh pheu tuyen dung
import tkinter as tk


class FunnelCanvas(tk.Canvas):
    # Dai mau xanh duong gradient tu nhat sang dam (Dat/Offer dam nhat)
    STAGE_COLORS = [
        "#DBEAFE",  # Nop ho so (rat nhat)
        "#93C5FD",  # Duyet CV (nhat)
        "#60A5FA",  # Phong van vong 1 (vua)
        "#2563EB",  # Phong van vong 2 (dam)
        "#1E3A8A",  # Dat/Offer (rat dam)
    ]
    REJECTED_COLOR = "#DC2626"  # Loai ung vien
    HIRED_COLOR = "#1E3A8A"     # Trung tuyen
    SEQUENTIAL_STAGES = [
        "Nộp hồ sơ", "Duyệt CV", "Phỏng vấn vòng 1", "Phỏng vấn vòng 2", "Đạt/Offer",
    ]

    def __init__(self, parent, on_stage_click=None, *args, **kwargs):
        kwargs.setdefault("bg", "#FFFFFF")
        kwargs.setdefault("highlightthickness", 1)
        kwargs.setdefault("highlightbackground", "#E2E8F0")
        super().__init__(parent, *args, **kwargs)
        self._stats_data = None
        self.on_stage_click = on_stage_click
        self.bind("<Configure>", self._khi_doi_co)

    def dat_so_lieu(self, stats):
        self._stats_data = stats
        self.ve_pheu()

    def _khi_doi_co(self, event):
        self.ve_pheu()

    def _gan_click(self, tag, stage_name):
        if not self.on_stage_click:
            return
        self.tag_bind(tag, "<Button-1>", lambda e, name=stage_name: self.on_stage_click(name))
        self.tag_bind(tag, "<Enter>", lambda e: self.config(cursor="hand2"))
        self.tag_bind(tag, "<Leave>", lambda e: self.config(cursor=""))

    @staticmethod
    def _mau_chu(hex_color):
        # Nen sang dung chu toi, nen dam dung chu trang de luon de doc
        r, g, b = (int(hex_color[i:i + 2], 16) for i in (1, 3, 5))
        return "#1E293B" if (0.299 * r + 0.587 * g + 0.114 * b) > 155 else "#FFFFFF"

    def ve_pheu(self):
        self.delete("all")
        width = self.winfo_width()
        height = self.winfo_height()
        if width <= 10 or height <= 10:
            width = int(self.cget("width")) or 460
            height = int(self.cget("height")) or 320

        if not self._stats_data or self._stats_data.get("total", 0) == 0:
            self.create_text(width / 2, height / 2, text="Chưa có dữ liệu tuyển dụng",
                             font=("Segoe UI", 11, "italic"), fill="#64748B")
            return

        total = self._stats_data.get("total", 0)
        hired = self._stats_data.get("hired_cont", 0)
        rejected = self._stats_data.get("rejected_cont", 0)
        hire_rate = self._stats_data.get("hire_rate", 0.0)

        stage_dict = {s["name"]: s for s in self._stats_data.get("stages", [])}
        funnel_items = []
        for name in self.SEQUENTIAL_STAGES:
            item = stage_dict.get(name, {"cont": 0, "percentage": 0.0})
            funnel_items.append({
                "name": name,
                "cont": item.get("cont", 0),
                "percentage": item.get("percentage", 0.0),
            })

        num_stages = len(funnel_items)
        top_margin = 16
        bottom_margin = 44
        left_margin = 24
        right_margin = 24

        available_height = height - top_margin - bottom_margin
        stage_height = available_height / num_stages
        padding = 3
        max_w = width - left_margin - right_margin
        min_w = max_w * 0.42

        for i, item in enumerate(funnel_items):
            color = self.STAGE_COLORS[i % len(self.STAGE_COLORS)]
            tag = f"stage_{i}"
            w_top = max_w - (i * (max_w - min_w) / num_stages)
            w_bot = max_w - ((i + 1) * (max_w - min_w) / num_stages)
            y_top = top_margin + i * stage_height + padding
            y_bot = top_margin + (i + 1) * stage_height - padding
            center_x = width / 2

            points = [
                center_x - w_top / 2, y_top,
                center_x + w_top / 2, y_top,
                center_x + w_bot / 2, y_bot,
                center_x - w_bot / 2, y_bot,
            ]
            self.create_polygon(points, fill=color, outline="#FFFFFF", width=2, tags=(tag,))

            label_text = f"{item['name']}: {item['cont']} ({item['percentage']}%)"
            self.create_text(center_x, (y_top + y_bot) / 2, text=label_text,
                             font=("Segoe UI", 10, "bold"), fill=self._mau_chu(color),
                             tags=(tag,))
            self._gan_click(tag, item["name"])

        footer_y = height - 20
        rejected_pct = round((rejected / total * 100), 1) if total > 0 else 0.0

        self.create_text(left_margin, footer_y, anchor="w",
                         text=f"Trúng tuyển: {hired} ({hire_rate}%)",
                         font=("Segoe UI", 10, "bold"), fill=self.HIRED_COLOR,
                         tags=("stage_hired",))
        self._gan_click("stage_hired", "Đạt/Offer")

        self.create_text(width - right_margin, footer_y, anchor="e",
                         text=f"Đã loại: {rejected} ({rejected_pct}%)",
                         font=("Segoe UI", 10, "bold"), fill=self.REJECTED_COLOR,
                         tags=("stage_rejected",))
        self._gan_click("stage_rejected", "Loại")
