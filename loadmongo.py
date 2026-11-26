
import logging

from pymongo import MongoClient, UpdateOne
from config import MONGO_URI, DB_NAME, COLLECTION_NAME


def load_to_mongodb(df):

    if df.empty:
        logging.warning("No records to insert.")
        return

    if not MONGO_URI:
        raise ValueError("MongoDB URI is missing in environment variables.")

    required_columns = ["video_id", "regionCode"]

    for column in required_columns:
        if column not in df.columns:
            raise ValueError(f"Missing required column: {column}")

    operations = []

    for record in df.to_dict("records"):

        video_id = record["video_id"]
        region_code = record["regionCode"]

        operations.append(
            UpdateOne(
                {
                    "video_id": video_id,
                    "regionCode": region_code
                },
                {
                    "$set": record
                },
                upsert=True
            )
        )

    client = MongoClient(
        MONGO_URI,
        serverSelectionTimeoutMS=10000
    )

    try:
        client.admin.command("ping")

        collection = client[DB_NAME][COLLECTION_NAME]

        result = collection.bulk_write(
            operations,
            ordered=False
        )

        logging.info(
            "MongoDB load completed. "
            "Inserted: %s, Updated: %s",
            result.upserted_count,
            result.modified_count
        )

        print(f"Inserted: {result.upserted_count}")
        print(f"Updated: {result.modified_count}")

    finally:
        client.close()
