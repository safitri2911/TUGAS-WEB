from typing import Optional
from app.core.database import get_connection
from app.models.user_model import User


class UserRepository:
    """
    LAYER REPOSITORY — kueri SQL untuk tabel users.
    Hanya berisi interaksi database, nol logika bisnis.
    """

    def find_by_username(self, username: str) -> Optional[User]:
        """Ambil user berdasarkan username. Return None jika tidak ada."""
        with get_connection() as conn:
            cursor = conn.cursor(dictionary=True)
            cursor.execute(
                "SELECT id, username, email, password_hash, role, is_active, created_at "
                "FROM users WHERE username = %s LIMIT 1",
                (username,),
            )
            row = cursor.fetchone()
            return User.from_db_row(row) if row else None

    def find_by_email(self, email: str) -> Optional[User]:
        """Ambil user berdasarkan email. Dipakai untuk cek duplikat email."""
        with get_connection() as conn:
            cursor = conn.cursor(dictionary=True)
            cursor.execute(
                "SELECT id, username, email, password_hash, role, is_active, created_at "
                "FROM users WHERE email = %s LIMIT 1",
                (email,),
            )
            row = cursor.fetchone()
            return User.from_db_row(row) if row else None

    def find_by_id(self, user_id: int) -> Optional[User]:
        """Ambil user berdasarkan ID."""
        with get_connection() as conn:
            cursor = conn.cursor(dictionary=True)
            cursor.execute(
                "SELECT id, username, email, password_hash, role, is_active, created_at "
                "FROM users WHERE id = %s LIMIT 1",
                (user_id,),
            )
            row = cursor.fetchone()
            return User.from_db_row(row) if row else None

    def create(
        self,
        username: str,
        email: str,
        password_hash: str,
        role: str = "mahasiswa",
    ) -> User:
        """Insert user baru ke database. Return User lengkap."""
        with get_connection() as conn:
            cursor = conn.cursor(dictionary=True)
            cursor.execute(
                "INSERT INTO users (username, email, password_hash, role) "
                "VALUES (%s, %s, %s, %s)",
                (username, email, password_hash, role),
            )
            conn.commit()
            new_id = cursor.lastrowid

        return self.find_by_id(new_id)