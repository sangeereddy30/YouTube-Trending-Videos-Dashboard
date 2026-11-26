
import logging

import pandas as pd

from datetime import datetime, timezone
from googleapiclient.discovery import build

from config import YOUTUBE_API_KEY, MAX_RESULTS, COUNTRIES
from loadmongo import load_to_mongodb


def extract_trending_videos(region_code):

    if not YOUTUBE_API_KEY:
        raise ValueError("YouTube API key is missing.")

    valid_regions = list(COUNTRIES.values())

    if region_code not in valid_regions:
        raise ValueError(
            f"Unsupported region code: {region_code}"
        )

    youtube = build(
        "youtube",
        "v3",
        developerKey=YOUTUBE_API_KEY
    )

    response = youtube.videos().list(
        part="snippet,statistics",
        chart="mostPopular",
        regionCode=region_code,
        maxResults=MAX_RESULTS
    ).execute()

    return response.get("items", [])


def transform_data(items, region_code):

    data = []

    fetched_at = datetime.now(timezone.utc)

    for item in items:

        video_id = item["id"]

        snippet = item["snippet"]
        statistics = item.get("statistics", {})
        thumbnails = snippet.get("thumbnails", {})

        thumbnail_url = (
            thumbnails.get("high", {}).get("url")
            or thumbnails.get("medium", {}).get("url")
            or thumbnails.get("default", {}).get("url")
        )

        video = {
            "video_id": video_id,
            "title": snippet.get("title", "Unknown"),
            "channel": snippet.get("channelTitle", "Unknown"),
            "publishedAt": snippet.get("publishedAt"),
            "category": snippet.get("categoryId"),

            "views": int(statistics.get("viewCount", 0)),
            "likes": int(statistics.get("likeCount", 0)),
            "comments": int(statistics.get("commentCount", 0)),

            "thumbnail": thumbnail_url,

            "videoUrl": (
                f"https://www.youtube.com/watch?v={video_id}"
            ),

            "regionCode": region_code,
            "fetchedAt": fetched_at
        }

        data.append(video)

    return pd.DataFrame(data)


def fetch_region_videos(region_code):

    logging.info(
        "Starting extraction for region: %s",
        region_code
    )
    # Step 1: Extract
    items = extract_trending_videos(region_code)
    # Step 2: Transform
    df = transform_data(items, region_code)
    # Step 3: Load
    if not df.empty:
        load_to_mongodb(df)

    logging.info(
        "Completed region %s. Fetched %s videos.",
        region_code,
        len(df)
    )

    return df


if __name__ == "__main__":

    # Standalone test
    region_code = "IN"

    df = fetch_region_videos(region_code)

    print(df.head())
    print(f"\nTotal videos fetched: {len(df)}")
