import os

BASE_DIR = os.path.dirname(os.path.abspath(__file__))

UPLOAD_DIR = os.path.join(BASE_DIR, "../uploads")
OUTPUT_DIR = os.path.join(BASE_DIR, "../generated")

MONGO_URL = "mongodb://localhost:27017"
MONGO_DB = "resume_ai"
MONGO_COLLECTION = "processed_resumes"
