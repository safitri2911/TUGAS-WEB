import bcrypt
from app.repositories.user_repository import UserRepository
from app.core.security import create_access_token, create_refresh_token, decode_token


class AuthService:
    """
    LAYER SERVICE — logika bisnis autentikasi.

    Yang ada di sini:
    ✅ Hashing password (bcrypt)
    ✅ Verifikasi password
    ✅ Pembuatan JWT payload
    ✅ Pengecekan duplikat username/email
    ✅ Validasi refresh token

    Yang TIDAK ada di sini:
    ❌ Response HTTP (itu tugas Controller)
    ❌ Cookie (itu tugas Controller)
    ❌ Query SQL (itu tugas Repository)
    """

    def __init__(self):
        self.repo = UserRepository()

    # ─── Password Utilities ───────────────────────────────────────────────────

    def hash_password(self, plain_password: str) -> str:
        """Enkripsi password dengan bcrypt. Return hash string."""
        salt = bcrypt.gensalt(rounds=12)
        hashed = bcrypt.hashpw(plain_password.encode("utf-8"), salt)
        return hashed.decode("utf-8")

    def verify_password(self, plain_password: str, hashed_password: str) -> bool:
        """Verifikasi password plain terhadap hash. Return True/False."""
        return bcrypt.checkpw(
            plain_password.encode("utf-8"),
            hashed_password.encode("utf-8"),
        )

    # ─── Business Logic ───────────────────────────────────────────────────────

    def register(
        self, username: str, email: str, password: str, role: str = "mahasiswa"
    ) -> dict:
        """
        Daftarkan user baru.
        Business rules:
        - Username harus unik
        - Email harus unik
        Return: data user publik (tanpa hash)
        """
        if self.repo.find_by_username(username):
            raise ValueError(f"Username '{username}' sudah terdaftar")

        if self.repo.find_by_email(email):
            raise ValueError(f"Email '{email}' sudah terdaftar")

        password_hash = self.hash_password(password)
        new_user = self.repo.create(username, email, password_hash, role)
        return new_user.to_public_dict()

    def login(self, username: str, password: str) -> dict:
        """
        Autentikasi user.
        Return: {"user": {...}, "access_token": "...", "refresh_token": "..."}
        Lempar ValueError jika gagal.
        """
        user = self.repo.find_by_username(username)

        # Pesan error sengaja sama (tidak bocorkan info "username tidak ada")
        if not user or not self.verify_password(password, user.password_hash):
            raise ValueError("Username atau password salah")

        if not user.is_active:
            raise ValueError("Akun Anda telah dinonaktifkan. Hubungi admin.")

        # Buat JWT payload
        token_payload = {
            "sub": str(user.id),
            "username": user.username,
            "role": user.role,
        }

        access_token = create_access_token(token_payload)
        refresh_token = create_refresh_token(token_payload)

        return {
            "user": user.to_public_dict(),
            "access_token": access_token,
            "refresh_token": refresh_token,
        }

    def refresh(self, refresh_token: str) -> dict:
        """
        Buat access token baru dari refresh token.
        Return: {"access_token": "..."}
        Lempar ValueError jika refresh token tidak valid atau bukan tipe refresh.
        """
        try:
            payload = decode_token(refresh_token)
        except Exception:
            raise ValueError("Refresh token tidak valid atau sudah kedaluwarsa")

        if payload.get("type") != "refresh":
            raise ValueError("Token yang diberikan bukan refresh token")

        # Pastikan user masih ada dan aktif
        user = self.repo.find_by_id(int(payload["sub"]))
        if not user or not user.is_active:
            raise ValueError("User tidak ditemukan atau tidak aktif")

        # Buat access token baru
        new_payload = {
            "sub": str(user.id),
            "username": user.username,
            "role": user.role,
        }
        new_access_token = create_access_token(new_payload)

        return {
            "access_token": new_access_token,
            "user": user.to_public_dict(),
        }