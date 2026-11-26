import pandas as pd
import pymongo

df = pd.DataFrame([
    {"name": "Alice", "age": 25},
    {"name": "Bob", "age": 30}
])

client = pymongo.MongoClient("mongodb+srv://ticket:ticket@youtubecluster.g5piuwa.mongodb.net/?compressors=zlib")
db = client["test_db"]
collection = db["people"]
collection.insert_many(df.to_dict("records"))

print("✅ Data inserted successfully!")
