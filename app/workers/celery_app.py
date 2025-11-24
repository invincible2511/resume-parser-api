from celery import Celery

celery = Celery(
    "resume_processor",
    broker="redis://localhost:6379/0",
    backend="redis://localhost:6379/1"
)

celery.conf.update(
    task_routes={
        "tasks.process_resume_task": {"queue": "resume_queue"},
    },
    task_serializer="json",
    result_serializer="json",
    accept_content=["json"],
    timezone="Asia/Kolkata",
    enable_utc=True,
    task_default_queue="default",
    worker_concurrency=1,  # safe for Windows
)

if __name__ == "__main__":
    celery.start()
