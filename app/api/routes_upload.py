import uuid
import os
from fastapi import APIRouter, UploadFile, File
from app.workers.tasks import process_resume_task
from app.config import UPLOAD_DIR
from app.utils.logger import logger

router = APIRouter(prefix="/upload", tags=["Upload"])


@router.post("/")
async def upload_resume(file: UploadFile = File(...)):
    resume_id = str(uuid.uuid4())

    os.makedirs(UPLOAD_DIR, exist_ok=True)

    file_path = f"{UPLOAD_DIR}/{resume_id}_{file.filename}"

    with open(file_path, "wb") as f:
        f.write(await file.read())
    
    # Asynchronous execution
    # task = process_resume_task.delay(resume_id, file_path)

    # Synchronous execution
    task = process_resume_task.apply(args=[resume_id, file_path])


    return {
        "resume_id": resume_id,
        "task_id": task.id,
        "status_url": f"/status/{resume_id}"
    }
