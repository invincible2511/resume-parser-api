from .celery_app import celery
from app.services.text_extraction import extract_text_from_file
from app.services.resume_parser import parse_resume
from app.services.resume_formatter import format_resume
from app.services.mongo_service import save_resume_result
from app.utils.logger import logger
import traceback


@celery.task(name="tasks.process_resume_task", bind=True, max_retries=3)
def process_resume_task(self, resume_id: str, file_path: str):
    logger.info(f"[Worker] Processing started: resume_id={resume_id}")

    try:
        # Step 1: Extract plain text
        raw_text = extract_text_from_file(file_path)
        logger.info(f"[Worker] Extracted text length={len(raw_text)}")

        # Step 2: Parse resume content
        parsed_data = parse_resume(raw_text)

        # Step 3: Format the final output
        formatted_output = format_resume(parsed_data)

        # Step 4: Store results in MongoDB
        save_resume_result(resume_id, formatted_output)

        logger.info("[Worker] Resume processed successfully")

        return {
            "resume_id": resume_id,
            "status": "completed",
            "result": formatted_output
        }

    except Exception as exc:
        logger.error(f"[Worker] Error: {exc}")
        logger.error(traceback.format_exc())

        # Retry
        raise self.retry(exc=exc, countdown=5)
