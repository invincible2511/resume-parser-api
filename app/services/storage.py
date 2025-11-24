from pymongo import MongoClient
import os

MONGO_URI = os.getenv("MONGO_URI", "mongodb://localhost:27017")
client = MongoClient(MONGO_URI)

db = client["resume_ai"]
collection = db["processed_resumes"]


def save_processing_result(resume_id: str, data: dict):
    payload = {
        "resume_id": resume_id,
        "data": data
    }

    collection.update_one(
        {"resume_id": resume_id},
        {"$set": payload},
        upsert=True
    )
