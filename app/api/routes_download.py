from fastapi import APIRouter, HTTPException
from fastapi.responses import FileResponse
from app.services.mongo_service import get_result

router = APIRouter(prefix="/download", tags=["Download"])


@router.get("/{resume_id}")
def download_resume(resume_id: str):
    result = get_result(resume_id)

    if not result or "output_file" not in result:
        raise HTTPException(
            status_code=404, detail="Resume not ready or not found")

    file_path = result["output_file"]

    return FileResponse(
        file_path,
        media_type="application/vnd.openxmlformats-officedocument.wordprocessingml.document",
        filename=f"{resume_id}_standard.docx"
    )
