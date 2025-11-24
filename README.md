**Resume Generation Using AI**

A small Flask-based service to parse and generate resumes using AI tools and background workers. This project accepts uploaded resume files, extracts text, parses and formats the data, and produces a downloadable resume using a template. It uses Celery for background processing and MongoDB for storage/state.

**Features**
- **Upload**: Accept resume files for processing.
- **Background processing**: Uses Celery workers to parse and generate resumes asynchronously.
- **Storage**: Persists metadata and processing status in MongoDB.
- **Download**: Retrieve the generated resume once processing completes.

**Requirements**
- Python 3.10+ (adjust to your environment)
- `requirements.txt` contains the Python dependencies used by the project.
- MongoDB instance for storing job metadata.
- A message broker for Celery (Redis or RabbitMQ). Example: Redis.

**Quickstart (Local, Windows PowerShell)**
1. Create and activate a virtual environment:

```powershell
python -m venv venv
; .\venv\Scripts\Activate.ps1
```

2. Install dependencies:

```powershell
pip install -r requirements.txt
```

3. Set required environment variables (example):

```powershell
$env:MONGO_URI = "mongodb://localhost:27017/resumeai"
$env:CELERY_BROKER_URL = "redis://localhost:6379/0"
$env:CELERY_RESULT_BACKEND = "redis://localhost:6379/0"
$env:FLASK_ENV = "development"
```

4. Start the message broker (e.g., Redis) and MongoDB.

5. Start a Celery worker (from repository root):

```powershell
celery -A workers.celery_app.celery_app worker --loglevel=info
```

6. Run the Flask server:

```powershell
python server.py
```

7. Use the API:
- `POST /api/upload` — upload a resume file (multipart form). Returns a job id.
- `GET /api/status/<job_id>` — check job status (pending/processing/done/failed).
- `GET /api/download/<job_id>` — download the generated resume when ready.

Refer to `app/api/` for the exact route names and request/response formats.

**Development notes**
- Logs are written to the `logs/` directory.
- Uploaded files are stored in `uploads/`.
- The `services/` layer contains parsing, formatting, and storage logic — good place for enhancements.

**Testing and linting**
- There are no automated tests included by default. Add `pytest` tests under `tests/` for main flows.

**Contributing**
- Fork the repo, create a feature branch, and open a pull request.

**License**
- See the `LICENSE` file in the repository root.

If you'd like, I can also:
- Add example curl or Postman requests for the API endpoints.
- Create a small `docker-compose.yml` to run Redis + Mongo + the app for local development.

---
Generated/updated on request.

