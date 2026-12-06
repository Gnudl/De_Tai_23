import os
import sys
import json
import shutil
import tempfile
from datetime import datetime


class JSONCorruptedError(Exception):
    """Ngoai le nem ra khi file JSON bi hong cu phap va khong the khoi phuc tu backup."""
    pass


def lay_thu_muc_goc():
    """Xac dinh thu muc goc cua ung dung mot cach an toan."""
    if getattr(sys, "frozen", False):
        return os.path.dirname(sys.executable)
    return os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))


class FileManager:
    """Doc, ghi va sao luu file JSON."""

    def __init__(self, base_dir=None, backup_dir=None):
        self.base_dir = os.path.abspath(base_dir) if base_dir else lay_thu_muc_goc()

        if backup_dir:
            self.backup_dir = os.path.abspath(backup_dir)
        else:
            # Duong dan backup chuan duy nhat: backups/ tai goc du an
            self.backup_dir = os.path.join(self.base_dir, "backups")

        # Dam bao thu muc backup ton tai
        os.makedirs(self.backup_dir, exist_ok=True)

    def lay_duong_dan(self, filepath):
        """Chuyen doi duong dan tuong doi thanh tuyet doi dua tren base_dir."""
        if os.path.isabs(filepath):
            return filepath
        return os.path.abspath(os.path.join(self.base_dir, filepath))

    def tim_sao_luu_moi(self, filepath):
        """Tim kiem ban sao luu (.bak) hop le gan nhat trong thu muc backups."""
        filename = os.path.basename(filepath)
        name_no_ext = os.path.splitext(filename)[0]

        candidates = []
        if os.path.exists(self.backup_dir):
            for entry in os.listdir(self.backup_dir):
                # Khop mau: name_no_ext*.bak hoac name_no_ext*.json.bak
                if entry.startswith(name_no_ext) and (entry.endswith(".bak") or entry.endswith(".bak.latest")):
                    full_path = os.path.join(self.backup_dir, entry)
                    if os.path.isfile(full_path):
                        candidates.append(full_path)

        # Sap xep theo thoi gian chinh sua moi nhat truoc
        candidates.sort(key=lambda p: os.path.getmtime(p), reverse=True)

        for candidate_path in candidates:
            # Kiem tra ban backup co doc duoc JSON hop le va khong rong hay khong
            if os.path.getsize(candidate_path) == 0:
                continue
            try:
                with open(candidate_path, "r", encoding="utf-8") as bf:
                    content = bf.read().strip()
                    if content:
                        json.loads(content)
                        return candidate_path
            except (json.JSONDecodeError, OSError):
                # Bo qua ban backup hong, tiep tuc tim ban cu hon
                continue

        return None

    def tao_sao_luu(self, filepath):
        """Tao ban sao luu cho file hien tai vao thu muc backup."""
        abs_path = self.lay_duong_dan(filepath)
        if not os.path.exists(abs_path) or os.path.getsize(abs_path) == 0:
            return None

        os.makedirs(self.backup_dir, exist_ok=True)
        filename = os.path.basename(abs_path)
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S_%f")
        backup_filename = f"{filename}_{timestamp}.bak"
        backup_path = os.path.join(self.backup_dir, backup_filename)

        # Sao chep du lieu hien tai sang file backup
        shutil.copy2(abs_path, backup_path)

        # Cap nhat them ban sao luu moi nhat de de truy vet
        latest_path = os.path.join(self.backup_dir, f"{filename}.bak")
        shutil.copy2(abs_path, latest_path)

        return backup_path

    def phuc_hoi_sao_luu(self, backup_filepath, target_filepath):
        """Khoi phuc du lieu tu ban backup sang file dich bang ghi nguyen tu."""
        abs_target = self.lay_duong_dan(target_filepath)
        with open(backup_filepath, "r", encoding="utf-8") as bf:
            data = json.load(bf)
        # Ghi lai vao file dich nhung khong tao backup moi trong luc khoi phuc
        self.ghi_json(abs_target, data, backup=False)

    def doc_json(self, filepath, default=None):
        """Doc du lieu tu file JSON mot cach an toan."""
        abs_path = self.lay_duong_dan(filepath)
        effective_default = [] if default is None else default

        # 1. Truong hop file chua ton tai
        if not os.path.exists(abs_path):
            os.makedirs(os.path.dirname(abs_path), exist_ok=True)
            self.ghi_json(abs_path, effective_default, backup=False)
            return effective_default

        # 2. Truong hop file 0-byte
        if os.path.getsize(abs_path) == 0:
            return effective_default

        # 3. Doc va phan tich cu phap JSON
        try:
            with open(abs_path, "r", encoding="utf-8") as f:
                content = f.read().strip()
                if not content:
                    return effective_default
                return json.loads(content)
        except json.JSONDecodeError as decode_err:
            # 4. JSON sai cu phap -> tu dong tim ban backup gan nhat
            backup_file = self.tim_sao_luu_moi(abs_path)
            if backup_file:
                self.phuc_hoi_sao_luu(backup_file, abs_path)
                with open(abs_path, "r", encoding="utf-8") as f:
                    return json.load(f)
            else:
                raise JSONCorruptedError(
                    f"File dữ liệu '{abs_path}' bị lỗi cú pháp JSON ({decode_err}), "
                    f"và không tìm thấy bất kỳ bản backup .bak hợp lệ nào để khôi phục."
                )

    def ghi_json(self, filepath, data, backup=True):
        """Ghi JSON qua file tam va sao luu du lieu cu."""
        abs_path = self.lay_duong_dan(filepath)
        target_dir = os.path.dirname(abs_path)
        os.makedirs(target_dir, exist_ok=True)

        # Sao luu du lieu cu neu co va duoc yeu cau
        if backup and os.path.exists(abs_path) and os.path.getsize(abs_path) > 0:
            self.tao_sao_luu(abs_path)

        # Tao file tam .tmp trong cung thu muc de ghi nguyen tu
        fd, temp_path = tempfile.mkstemp(
            dir=target_dir,
            prefix=f".{os.path.basename(abs_path)}.",
            suffix=".tmp"
        )

        try:
            # Ghi du lieu vao file tam
            with os.fdopen(fd, "w", encoding="utf-8") as tmp_file:
                json.dump(data, tmp_file, ensure_ascii=False, indent=2)
                tmp_file.flush()
                os.fsync(tmp_file.fileno())

            # Kiem tra tinh toan ven cua file tam
            with open(temp_path, "r", encoding="utf-8") as verify_file:
                json.load(verify_file)

            # Hoan doi nguyen tu thay the file chinh
            os.replace(temp_path, abs_path)
        except Exception as write_err:
            # Don dep file tam neu co loi
            if os.path.exists(temp_path):
                try:
                    os.remove(temp_path)
                except OSError:
                    pass
            raise write_err
