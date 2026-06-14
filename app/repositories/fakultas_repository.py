from typing import Optional
from app.core.database import get_connection
from app.models.fakultas_model import Fakultas


class FakultasRepository:
    """
    LAYER REPOSITORY — hanya berisi kueri SQL murni.
    Tidak ada logika bisnis, tidak ada format response.
    Kembalikan: Fakultas object, list of Fakultas, atau None.
    """

    def find_all(self) -> list[Fakultas]:
        """Ambil semua data fakultas."""
        with get_connection() as conn:
            cursor = conn.cursor(dictionary=True)
            cursor.execute(
                "SELECT id, kode_fakultas, nama_fakultas, created_at, updated_at "
                "FROM fakultas ORDER BY id ASC"
            )
            rows = cursor.fetchall()
            return [Fakultas.from_db_row(row) for row in rows]

    def find_by_id(self, fakultas_id: int) -> Optional[Fakultas]:
        """Cari fakultas berdasarkan ID. Return None jika tidak ditemukan."""
        with get_connection() as conn:
            cursor = conn.cursor(dictionary=True)
            cursor.execute(
                "SELECT id, kode_fakultas, nama_fakultas, created_at, updated_at "
                "FROM fakultas WHERE id = %s",
                (fakultas_id,),
            )
            row = cursor.fetchone()
            return Fakultas.from_db_row(row) if row else None

    def find_by_kode(self, kode: str) -> Optional[Fakultas]:
        """Cari fakultas berdasarkan kode. Dipakai untuk cek duplikat."""
        with get_connection() as conn:
            cursor = conn.cursor(dictionary=True)
            cursor.execute(
                "SELECT id, kode_fakultas, nama_fakultas, created_at, updated_at "
                "FROM fakultas WHERE kode_fakultas = %s",
                (kode,),
            )
            row = cursor.fetchone()
            return Fakultas.from_db_row(row) if row else None

    def create(self, kode_fakultas: str, nama_fakultas: str) -> Fakultas:
        """Insert fakultas baru, return Fakultas yang baru dibuat."""
        with get_connection() as conn:
            cursor = conn.cursor(dictionary=True)
            cursor.execute(
                "INSERT INTO fakultas (kode_fakultas, nama_fakultas) VALUES (%s, %s)",
                (kode_fakultas, nama_fakultas),
            )
            conn.commit()
            new_id = cursor.lastrowid

        # Ambil data lengkap (termasuk created_at dari DB)
        return self.find_by_id(new_id)

    def update(
        self,
        fakultas_id: int,
        kode_fakultas: Optional[str] = None,
        nama_fakultas: Optional[str] = None,
    ) -> Optional[Fakultas]:
        """Update fakultas. Hanya field yang diberikan yang di-update (PATCH style)."""
        fields, values = [], []

        if kode_fakultas is not None:
            fields.append("kode_fakultas = %s")
            values.append(kode_fakultas)
        if nama_fakultas is not None:
            fields.append("nama_fakultas = %s")
            values.append(nama_fakultas)

        if not fields:
            return self.find_by_id(fakultas_id)  # Tidak ada yang diubah

        values.append(fakultas_id)
        sql = f"UPDATE fakultas SET {', '.join(fields)}, updated_at = NOW() WHERE id = %s"

        with get_connection() as conn:
            cursor = conn.cursor()
            cursor.execute(sql, tuple(values))
            conn.commit()

        return self.find_by_id(fakultas_id)

    def delete(self, fakultas_id: int) -> bool:
        """Hapus fakultas. Return True jika berhasil, False jika ID tidak ada."""
        with get_connection() as conn:
            cursor = conn.cursor()
            cursor.execute(
                "DELETE FROM fakultas WHERE id = %s", (fakultas_id,)
            )
            conn.commit()
            return cursor.rowcount > 0