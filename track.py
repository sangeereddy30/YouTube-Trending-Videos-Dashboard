import logging
from datetime import datetime

# Setup logging
logging.basicConfig(
    filename="etl_log.txt",
    level=logging.INFO,
    format="%(asctime)s - %(levelname)s - %(message)s"
)

logging.info("🚀 Starting YouTube ETL Pipeline...")

try:
    # --- your existing ETL code ---
    logging.info("✅ Data extraction successful.")
    logging.info("✅ Data loaded to MongoDB successfully.")

except Exception as e:
    logging.error(f"❌ Error occurred: {str(e)}")

logging.info("🏁 ETL Pipeline completed.\n")
