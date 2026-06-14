from dataclasses import dataclass
from typing import Optional
from datetime import datetime


@dataclass
class User:
    """
    Representasi baris tabel `users` di database.
    Field `password_hash` TIDAK pernah dikirim ke response.
    """
    id: Optional[int]
    username: str
    email: str
    password_hash: str
    role: str = "mahasiswa"          # default role
    is_active: bool = True
    created_at: Optional[datetime] = None

    @classmethod
    def from_db_row(cls, row: dict) -> "User":
        return cls(
            id=row.get("id"),
            username=row.get("username", ""),
            email=row.get("email", ""),
            password_hash=row.get("password_hash", ""),
            role=row.get("role", "mahasiswa"),
            is_active=bool(row.get("is_active", True)),
            created_at=row.get("created_at"),
        )

    def to_public_dict(self) -> dict:
        """
        Dict aman untuk dikirim ke client.
        ⚠️  password_hash TIDAK disertakan.
        """
        return {
            "id": self.id,
            "username": self.username,
            "email": self.email,
            "role": self.role,
            "is_active": self.is_active,
            "created_at": str(self.created_at) if self.created_at else None,
        }