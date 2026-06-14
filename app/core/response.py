from typing import Any, Optional
from fastapi.responses import JSONResponse


def APIResponse(
    success: bool,
    message: str,
    data: Optional[Any] = None,
    status_code: int = 200,
    errors: Optional[Any] = None,
) -> JSONResponse:
    """
    Standar response seluruh aplikasi.

    Format:
    {
        "success": true/false,
        "message": "...",
        "data": {...} | null,
        "errors": null | {...}
    }
    """
    body = {
        "success": success,
        "message": message,
        "data": data,
        "errors": errors,
    }
    return JSONResponse(content=body, status_code=status_code)