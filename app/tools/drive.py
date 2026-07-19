from fastapi import APIRouter
from app.services.drive_service import list_files

router = APIRouter(prefix="/drive", tags=["Drive"])

@router.get("/files")
def get_files():
    return list_files()