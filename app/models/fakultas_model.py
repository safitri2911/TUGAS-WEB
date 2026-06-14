from dataclasses import dataclass
from typing import Optional
from datetime import datetime


@dataclass
class Fakultas:
    """
    Representasi baris tabel `fakultas` di database.
    Hanya data — zero business logic.
    """
    id: Optional[int]
    kode_fakultas: str
    nama_fakultas: str
    created_at: Optional[datetime] = None
    updated_at: Optional[datetime] = None

    @classmethod
    def from_db_row(cls, row: dict) -> "Fakultas":
        """Konversi dict hasil query → Fakultas object."""
        return cls(
            id=row.get("id"),
            kode_fakultas=row.get("kode_fakultas", ""),
            nama_fakultas=row.get("nama_fakultas", ""),
            created_at=row.get("created_at"),
            updated_at=row.get("updated_at"),
        )

    def to_dict(self) -> dict:
        """Konversi ke dict untuk dikirim ke response."""
        return {
            "id": self.id,
            "kode_fakultas": self.kode_fakultas,
            "nama_fakultas": self.nama_fakultas,
            "created_at": str(self.created_at) if self.created_at else None,
            "updated_at": str(self.updated_at) if self.updated_at else None,
        }