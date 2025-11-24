from pymongo import MongoClient
from app.config import MONGO_URL, MONGO_COLLECTION, MONGO_DB

client = MongoClient(MONGO_URL)
db = client[MONGO_DB]
collection = db[MONGO_COLLECTION]

def save_resume_result(resume_id: str, data: dict, output_file: str = None):
    """Save processing result into MongoDB."""
    doc = {
        "resume_id": resume_id,
        "data": data,
        "output_file": output_file
    }

    collection.update_one(
        {"resume_id": resume_id},
        {"$set": doc},
        upsert=True
    )

def get_result(resume_id: str):
    """Fetch processing result from MongoDB."""
    return collection.find_one({"resume_id": resume_id}, {"_id": 0})
