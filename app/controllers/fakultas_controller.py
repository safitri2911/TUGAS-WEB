from fastapi import APIRouter, Depends, Path
from app.schemas.fakultas_schema import FakultasCreate, FakultasUpdate
from app.services.fakultas_service import FakultasService
from app.core.response import APIResponse
from app.core.security import verify_token

router = APIRouter(prefix="/fakultas", tags=["Fakultas"])
service = FakultasService()

# ─────────────────────────────────────────────────────────────────────────────
# PUBLIC — tidak perlu token
# ─────────────────────────────────────────────────────────────────────────────

@router.get("/")
def get_all_fakultas():
    """Ambil semua data fakultas (publik)."""
    data = service.get_all()
    return APIResponse(
        success=True,
        message=f"Berhasil mengambil {len(data)} data fakultas",
        data=data,
    )


@router.get("/{fakultas_id}")
def get_fakultas_by_id(
    fakultas_id: int = Path(..., gt=0, description="ID Fakultas"),
):
    """Ambil satu fakultas berdasarkan ID (publik)."""
    try:
        data = service.get_by_id(fakultas_id)
        return APIResponse(success=True, message="Data fakultas ditemukan", data=data)
    except ValueError as e:
        return APIResponse(success=False, message=str(e), status_code=404)


# ─────────────────────────────────────────────────────────────────────────────
# PROTECTED — wajib Bearer Token
# ─────────────────────────────────────────────────────────────────────────────

@router.post("/", dependencies=[Depends(verify_token)], status_code=201)
def create_fakultas(body: FakultasCreate):
    """
    Buat fakultas baru.
    🔒 Membutuhkan Bearer Token.
    """
    try:
        data = service.create(body.kode_fakultas, body.nama_fakultas)
        return APIResponse(
            success=True,
            message="Fakultas berhasil dibuat",
            data=data,
            status_code=201,
        )
    except ValueError as e:
        return APIResponse(success=False, message=str(e), status_code=409)


@router.put("/{fakultas_id}", dependencies=[Depends(verify_token)])
def update_fakultas(
    body: FakultasUpdate,
    fakultas_id: int = Path(..., gt=0),
):
    """
    Update data fakultas.
    🔒 Membutuhkan Bearer Token.
    """
    try:
        data = service.update(
            fakultas_id, body.kode_fakultas, body.nama_fakultas
        )
        return APIResponse(success=True, message="Fakultas berhasil diperbarui", data=data)
    except ValueError as e:
        status = 404 if "tidak ditemukan" in str(e) else 409
        return APIResponse(success=False, message=str(e), status_code=status)


@router.delete("/{fakultas_id}", dependencies=[Depends(verify_token)])
def delete_fakultas(
    fakultas_id: int = Path(..., gt=0),
):
    """
    Hapus fakultas.
    🔒 Membutuhkan Bearer Token.
    """
    try:
        data = service.delete(fakultas_id)
        return APIResponse(
            success=True,
            message=f"Fakultas '{data['nama_fakultas']}' berhasil dihapus",
            data=data,
        )
    except ValueError as e:
        return APIResponse(success=False, message=str(e), status_code=404)