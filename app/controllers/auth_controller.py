from fastapi import APIRouter, Response, Depends
from app.schemas.user_schema import RegisterRequest, LoginRequest, RefreshRequest
from app.services.auth_service import AuthService
from app.core.response import APIResponse
from app.core.security import verify_token
from app.core.config import settings

router = APIRouter(prefix="/auth", tags=["Autentikasi"])
service = AuthService()

# ─── Konstanta Cookie ─────────────────────────────────────────────────────────
REFRESH_COOKIE_KEY = "refresh_token"
REFRESH_COOKIE_MAX_AGE = settings.JWT_REFRESH_EXPIRE_DAYS * 24 * 60 * 60  # detik


# ─────────────────────────────────────────────────────────────────────────────
# POST /auth/register
# ─────────────────────────────────────────────────────────────────────────────

@router.post("/register", status_code=201)
def register(body: RegisterRequest):
    """
    Daftarkan akun baru.
    Tidak perlu token.
    """
    try:
        user_data = service.register(
            username=body.username,
            email=body.email,
            password=body.password,
            role=body.role,
        )
        return APIResponse(
            success=True,
            message="Registrasi berhasil! Silakan login.",
            data=user_data,
            status_code=201,
        )
    except ValueError as e:
        return APIResponse(success=False, message=str(e), status_code=409)


# ─────────────────────────────────────────────────────────────────────────────
# POST /auth/login
# ─────────────────────────────────────────────────────────────────────────────

@router.post("/login")
def login(body: LoginRequest, response: Response):
    """
    Login dan dapatkan token.

    Response:
    - Body  → access_token + data user
    - Cookie → refresh_token (HttpOnly, Secure)
    """
    try:
        result = service.login(body.username, body.password)

        # Simpan refresh token di HttpOnly cookie (lebih aman dari localStorage)
        response.set_cookie(
            key=REFRESH_COOKIE_KEY,
            value=result["refresh_token"],
            httponly=True,      # Tidak bisa diakses JS → aman dari XSS
            secure=True,        # Hanya dikirim via HTTPS
            samesite="lax",     # Proteksi CSRF
            max_age=REFRESH_COOKIE_MAX_AGE,
            path="/auth/refresh",  # Cookie hanya dikirim ke endpoint refresh
        )

        return APIResponse(
            success=True,
            message="Login berhasil",
            data={
                "user": result["user"],
                "access_token": result["access_token"],
                # refresh_token di cookie, tidak perlu di body
            },
        )
    except ValueError as e:
        return APIResponse(success=False, message=str(e), status_code=401)


# ─────────────────────────────────────────────────────────────────────────────
# POST /auth/refresh
# ─────────────────────────────────────────────────────────────────────────────

@router.post("/refresh")
def refresh_token(body: RefreshRequest):
    """
    Perbarui access token menggunakan refresh token.

    Cara pakai: kirim refresh_token di body JSON.
    (Refresh token bisa diambil dari cookie atau disimpan client)
    """
    try:
        result = service.refresh(body.refresh_token)
        return APIResponse(
            success=True,
            message="Access token berhasil diperbarui",
            data={"access_token": result["access_token"], "user": result["user"]},
        )
    except ValueError as e:
        return APIResponse(success=False, message=str(e), status_code=401)


# ─────────────────────────────────────────────────────────────────────────────
# GET /auth/me  — cek siapa yang sedang login
# ─────────────────────────────────────────────────────────────────────────────

@router.get("/me")
def get_me(current_user: dict = Depends(verify_token)):
    """
    Ambil info user yang sedang login dari token.
    🔒 Membutuhkan Bearer Token.
    """
    return APIResponse(
        success=True,
        message="Data user berhasil diambil",
        data=current_user,
    )


# ─────────────────────────────────────────────────────────────────────────────
# POST /auth/logout
# ─────────────────────────────────────────────────────────────────────────────

@router.post("/logout", dependencies=[Depends(verify_token)])
def logout(response: Response):
    """
    Logout — hapus cookie refresh token.
    🔒 Membutuhkan Bearer Token.
    """
    response.delete_cookie(key=REFRESH_COOKIE_KEY, path="/auth/refresh")
    return APIResponse(success=True, message="Logout berhasil")