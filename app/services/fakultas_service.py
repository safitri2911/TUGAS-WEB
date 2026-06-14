from app.repositories.fakultas_repository import FakultasRepository
from app.models.fakultas_model import Fakultas


class FakultasService:
    """
    LAYER SERVICE — logika bisnis murni.
    - Validasi bisnis (bukan validasi format — itu tugas Schema).
    - Koordinasi antar repository jika perlu.
    - Return data mentah (dict / list of dict), BUKAN Response.
    - Lempar Exception jika terjadi pelanggaran bisnis.
    """

    def __init__(self):
        self.repo = FakultasRepository()

    def get_all(self) -> list[dict]:
        """Ambil semua fakultas. Kembalikan list of dict."""
        fakultas_list = self.repo.find_all()
        return [f.to_dict() for f in fakultas_list]

    def get_by_id(self, fakultas_id: int) -> dict:
        """
        Ambil satu fakultas by ID.
        Lempar ValueError jika tidak ditemukan.
        """
        fakultas = self.repo.find_by_id(fakultas_id)
        if not fakultas:
            raise ValueError(f"Fakultas dengan ID {fakultas_id} tidak ditemukan")
        return fakultas.to_dict()

    def create(self, kode_fakultas: str, nama_fakultas: str) -> dict:
        """
        Buat fakultas baru.
        Business rule: kode_fakultas harus unik.
        """
        existing = self.repo.find_by_kode(kode_fakultas)
        if existing:
            raise ValueError(
                f"Kode fakultas '{kode_fakultas}' sudah digunakan oleh "
                f"'{existing.nama_fakultas}'"
            )

        new_fakultas = self.repo.create(kode_fakultas, nama_fakultas)
        return new_fakultas.to_dict()

    def update(
        self,
        fakultas_id: int,
        kode_fakultas: str | None = None,
        nama_fakultas: str | None = None,
    ) -> dict:
        """
        Update fakultas.
        Business rules:
        - Fakultas harus ada.
        - Jika kode diubah, kode baru harus unik.
        """
        # Pastikan data ada
        existing = self.repo.find_by_id(fakultas_id)
        if not existing:
            raise ValueError(f"Fakultas dengan ID {fakultas_id} tidak ditemukan")

        # Cek duplikat kode jika kode diubah
        if kode_fakultas and kode_fakultas != existing.kode_fakultas:
            duplicate = self.repo.find_by_kode(kode_fakultas)
            if duplicate:
                raise ValueError(
                    f"Kode fakultas '{kode_fakultas}' sudah digunakan"
                )

        updated = self.repo.update(fakultas_id, kode_fakultas, nama_fakultas)
        return updated.to_dict()

    def delete(self, fakultas_id: int) -> dict:
        """
        Hapus fakultas.
        Business rule: fakultas harus ada sebelum dihapus.
        Return data terakhir fakultas yang dihapus (untuk konfirmasi).
        """
        existing = self.repo.find_by_id(fakultas_id)
        if not existing:
            raise ValueError(f"Fakultas dengan ID {fakultas_id} tidak ditemukan")

        # TODO: cek apakah ada program studi yang masih pakai fakultas ini
        # prodi_count = self.prodi_repo.count_by_fakultas(fakultas_id)
        # if prodi_count > 0:
        #     raise ValueError("Tidak bisa hapus, masih ada prodi yang terdaftar")

        self.repo.delete(fakultas_id)
        return existing.to_dict()