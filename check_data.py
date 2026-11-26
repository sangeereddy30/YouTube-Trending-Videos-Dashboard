from pymongo import MongoClient
from config import MONGO_URI, DB_NAME, COLLECTION_NAME

client = MongoClient(MONGO_URI)
db = client[DB_NAME]
collection = db[COLLECTION_NAME]

latest = collection.find().sort("fetchedAt", -1).limit(1)
for doc in latest:
    print("Latest fetchedAt:", doc["fetchedAt"])
