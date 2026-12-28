import os

def get_secret(key, default=None):
    value = os.getenv(key)

    if value:
        return value

    try:
        import streamlit as st
        return st.secrets.get(key, default)
    except Exception:
        return default


YOUTUBE_API_KEY = get_secret("YOUTUBE_API_KEY")
MONGO_URI = get_secret("MONGO_URI")

DB_NAME = "YouTubeData"
COLLECTION_NAME = "TrendingVideos"

COUNTRIES = {
    "India": "IN",
    "United States": "US",
    "United Kingdom": "GB",
    "Canada": "CA",
    "Australia": "AU",
    "Germany": "DE",
    "Japan": "JP",
    "France": "FR",
    "Brazil": "BR",
    "South Korea": "KR",
    "Singapore": "SG",
    "United Arab Emirates": "AE",
    "Mexico": "MX",
    "Italy": "IT",
    "Spain": "ES"
}

REGION_CODE = "US"
MAX_RESULTS = 30
