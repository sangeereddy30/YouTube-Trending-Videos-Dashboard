
import logging
import argparse
from config import REGION_CODE, COUNTRIES
from fetchmore import fetch_region_videos
# LOGGING CONFIGURATION
logging.basicConfig(
    filename="etl_log.txt",
    level=logging.INFO,
    format="%(asctime)s - %(levelname)s - %(message)s",
    encoding="utf-8"
)

def main():

    parser = argparse.ArgumentParser(
        description="YouTube Country-wise ETL Pipeline"
    )

    parser.add_argument(
        "--region",
        default=REGION_CODE,
        choices=list(COUNTRIES.values()),
        help="Country code, e.g. IN, US, GB"
    )

    args = parser.parse_args()
    region_code = args.region

    logging.info("🚀 Starting YouTube ETL Pipeline for %s", region_code)

    try:
        # 1. Extract, transform and load
        df = fetch_region_videos(region_code)

        if df.empty:
            logging.warning(
                "No videos returned for region %s", region_code
            )
            print("No videos found.")
        else:
            logging.info(
                "✅ Data extraction and MongoDB loading successful."
            )
            logging.info(
                "Total videos processed: %s", len(df)
            )
            print("ETL Pipeline completed successfully!")
            print(f"Region: {region_code}")
            print(f"Videos processed: {len(df)}")

    except Exception as e:
        logging.exception("❌ ETL Pipeline failed: %s", str(e))
        print(f"Error occurred: {e}")

    finally:
        logging.info("🏁 ETL Pipeline completed.\n")


if __name__ == "__main__":
    main()
