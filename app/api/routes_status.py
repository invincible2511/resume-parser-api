from fastapi import APIRouter
from app.services.mongo_service import get_result

router = APIRouter(prefix="/status", tags=["Status"])


@router.get("/{resume_id}")
def check_status(resume_id: str):
    result = get_result(resume_id)

    if not result:
        return {"resume_id": resume_id, "status": "processing"}

    return {
        "resume_id": resume_id,
        "status": "completed",
        "data": result.get("data", {}),
        "download_url": f"/download/{resume_id}"
    }
