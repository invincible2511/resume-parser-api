# resume-parser-api

A FastAPI service (personal project, 2025) that takes an uploaded resume (PDF, DOCX or image), extracts its text, parses out contact details, skills, experience and education, and stores the result as JSON in MongoDB.

It parses resumes into structured JSON. Despite the original repository name, it does not generate resume documents and does not call a generative AI model.

## What it does

- `POST /upload/` takes a multipart `file`, saves it under `uploads/` as `<uuid>_<filename>`, runs the processing task and returns a `resume_id`.
- `GET /status/{resume_id}` returns `processing` until a result exists, then `completed` with the parsed data.
- Parsing extracts email, phone number, skills matched against a fixed list, experience phrases (for example "N years", "worked as ...") and education phrases (degree and institution keywords). It also keeps the first 500 characters as a summary.
- The parsed fields are mapped onto the JSON schema in `app/template/resume_template.json` and stored in MongoDB.

## How it works

```
POST /upload/  (app/api/routes_upload.py)
   |  save file to uploads/
   v
process_resume_task  (app/workers/tasks.py, Celery task; currently run in-process via .apply())
   |-- extract_text_from_file   services/text_extraction.py
   |      .pdf  -> PyMuPDF
   |      .docx -> python-docx
   |      .doc  -> mammoth
   |      .png/.jpg/.jpeg -> Tesseract OCR (pytesseract)
   |-- parse_resume              services/resume_parser.py   (regex + skill list + spaCy tokens)
   |-- format_resume             services/resume_formatter.py (fills the JSON template)
   `-- save_resume_result        services/mongo_service.py   (upsert by resume_id)
                                        |
GET /status/{resume_id}  <--------------  MongoDB  resume_ai.processed_resumes
```

## Tech stack

Python, FastAPI, Uvicorn, Celery (Redis broker), MongoDB (PyMongo), spaCy, NLTK, PyMuPDF, python-docx, mammoth, Tesseract via pytesseract.

## How to run

Prerequisites:

- Python 3.10 or newer (not pinned in the repo)
- MongoDB on `localhost:27017` (hardcoded in `app/config.py`)
- Tesseract installed and on `PATH`, needed only for image uploads
- Redis on `localhost:6379`, needed only if you run tasks through a Celery worker (see below)

Install and run:

```bash
python -m venv .venv
source .venv/bin/activate              # Windows: .venv\Scripts\activate
pip install -r requirements.txt        # includes the spaCy en_core_web_sm model
python -m nltk.downloader stopwords    # resume_parser loads the NLTK stopwords corpus at import time
python server.py                       # uvicorn on 0.0.0.0:8000 with auto-reload
```

Try it:

```bash
curl -F "file=@resume.pdf" http://localhost:8000/upload/
curl http://localhost:8000/status/<resume_id>
```

Interactive API docs are served by FastAPI at `http://localhost:8000/docs`.

Configuration: the active code reads no environment variables. Storage locations are set in `app/config.py` (upload and output directories, MongoDB URL, database and collection) and broker URLs in `app/workers/celery_app.py`.

To run through a Celery worker instead of in-process, swap `.apply(args=[...])` for `.delay(...)` in `routes_upload.py`, then start a worker that consumes the queue the task is routed to:

```bash
celery -A app.workers.celery_app:celery worker -Q resume_queue --loglevel=info
# on Windows add: --pool=solo
```

## Project structure

```
server.py                    starts uvicorn
app/
  main.py                    FastAPI app, CORS, router registration
  config.py                  paths and MongoDB settings
  api/                       upload, status and (unregistered) download routes
  services/                  text extraction, parsing, formatting, MongoDB access
  template/resume_template.json   output JSON shape
  workers/                   Celery app and the processing task
  utils/logger.py            logging setup
```

## Design notes

- **Processing is a Celery task even when run synchronously.** The pipeline is already isolated behind `process_resume_task`, so moving to a worker is a one-line change. The synchronous `.apply()` keeps local development free of Redis.
- **One dispatch point per file type.** `extract_text_from_file` picks an extractor by extension, so supporting a new format means adding one function.
- **Template-defined output.** The target JSON shape lives in `resume_template.json`, not in code, so the output schema can be reviewed and changed in one place.
- **Idempotent writes.** Results are upserted by `resume_id`, so re-running a job overwrites rather than duplicates.
- **Rule-based parsing.** Regex and a keyword list give predictable output that is easy to debug, at the cost of recall: unknown skills are missed, and experience and education come back as raw text snippets.

## Limitations and next steps

- No document output yet. `routes_download.py` is not registered in `app/main.py`, and `output_file` is never written. Next: render the template to DOCX and include the download router.
- Failures are invisible. Text extraction swallows exceptions and returns an empty string, and `/status` reports `processing` for unknown or failed IDs. Track an explicit job status (`queued`, `running`, `failed`, `completed`).
- Candidate name is not extracted (`name` is always empty). spaCy is loaded, but its entity recognition is not used.
- `.doc` files go through `mammoth`, which reads `.docx`, so legacy binary `.doc` files will likely produce no text.
- The client-supplied filename is used in the saved path without sanitising, and CORS allows all origins.
- `services/storage.py` duplicates `services/mongo_service.py` and is unused.
- `requirements.txt` is a full `pip freeze` including unused packages (for example `azure-storage-blob`). There are no tests.

## License

MIT. See `LICENSE`.
