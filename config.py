# YouTube API
YOUTUBE_API_KEY = "AIzaSyCMETYE1qmlMKzIms8ZGrU7qLwAIo6XkLs"
# MongoDB Atlas
MONGO_URI = "mongodb+srv://youtube_user:youtube@youtubecluster.g5piuwa.mongodb.net/"
DB_NAME = "YouTubeData"
COLLECTION_NAME = "TrendingVideos"

# Supported YouTube regions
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

# Default region for standalone ETL execution
REGION_CODE = "US"

# Number of videos to fetch per country
MAX_RESULTS = 30
