from pydantic import BaseModel, Field, field_validator


class FakultasCreate(BaseModel):
    """Schema untuk POST /fakultas — membuat fakultas baru."""
    kode_fakultas: str = Field(
        ...,
        min_length=2,
        max_length=10,
        description="Kode unik fakultas, contoh: FTIK",
    )
    nama_fakultas: str = Field(
        ...,
        min_length=3,
        max_length=100,
        description="Nama lengkap fakultas",
    )

    @field_validator("kode_fakultas")
    @classmethod
    def kode_harus_uppercase(cls, v: str) -> str:
        return v.strip().upper()

    @field_validator("nama_fakultas")
    @classmethod
    def nama_harus_title(cls, v: str) -> str:
        return v.strip().title()

    model_config = {"json_schema_extra": {"example": {
        "kode_fakultas": "FTIK",
        "nama_fakultas": "Fakultas Teknologi Informasi dan Komunikasi",
    }}}


class FakultasUpdate(BaseModel):
    """Schema untuk PUT /fakultas/{id} — update data fakultas."""
    kode_fakultas: str | None = Field(
        default=None, min_length=2, max_length=10
    )
    nama_fakultas: str | None = Field(
        default=None, min_length=3, max_length=100
    )

    @field_validator("kode_fakultas")
    @classmethod
    def kode_harus_uppercase(cls, v: str | None) -> str | None:
        return v.strip().upper() if v else v

    @field_validator("nama_fakultas")
    @classmethod
    def nama_harus_title(cls, v: str | None) -> str | None:
        return v.strip().title() if v else v