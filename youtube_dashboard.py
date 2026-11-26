
import streamlit as st
import pandas as pd
import plotly.express as px

from googleapiclient.discovery import build
from config import COUNTRIES, YOUTUBE_API_KEY
from fetchmore import fetch_region_videos


# ============================================================
# 1. PAGE CONFIGURATION
# ============================================================

st.set_page_config(
    page_title="TrendScope | YouTube Analytics",
    page_icon="▶️",
    layout="wide",
    initial_sidebar_state="expanded"
)


# ============================================================
# 2. CUSTOM CSS - STYLING ONLY
# No HTML content is used in dashboard sections.
# ============================================================

st.markdown("""
<style>

.stApp {
    background:
        radial-gradient(ellipse at 10% 0%, #172554 0%, transparent 35%),
        radial-gradient(ellipse at 90% 10%, #312e81 0%, transparent 30%),
        #080d1a;
    color: #F1F5F9;
}

.block-container {
    padding-top: 2rem;
    padding-bottom: 3rem;
    max-width: 1500px;
}

[data-testid="stSidebar"] {
    background: #101a30;
    border-right: 1px solid #263653;
}

h1, h2, h3, h4 {
    color: #FFFFFF !important;
}

p, label, .stCaption {
    color: #CBD5E1 !important;
}

[data-testid="stMetric"] {
    background: linear-gradient(145deg, #1e2b49, #111827);
    border: 1px solid #394b70;
    padding: 20px;
    border-radius: 16px;
}

[data-testid="stMetricLabel"] {
    color: #CBD5E1 !important;
}

[data-testid="stMetricValue"] {
    color: #FFFFFF !important;
    font-weight: 800;
}

.stButton > button {
    background: linear-gradient(90deg, #6366F1, #8B5CF6);
    color: white;
    border: none;
    border-radius: 10px;
    font-weight: 700;
    padding: 10px 15px;
}

.stButton > button:hover {
    background: linear-gradient(90deg, #4F46E5, #7C3AED);
    color: white;
}

div[data-baseweb="select"] > div,
div[data-baseweb="input"] > div {
    background-color: #172033;
    border: 1px solid #475569;
    border-radius: 10px;
}

[data-testid="stDataFrame"] {
    border: 1px solid #394b70;
    border-radius: 12px;
}

hr {
    border-color: #334155;
}

</style>
""", unsafe_allow_html=True)


# ============================================================
# 3. PLOTLY CHART STYLING
# ============================================================

def style_chart(fig, height=450):

    fig.update_layout(
        template="plotly_dark",
        paper_bgcolor="rgba(0,0,0,0)",
        plot_bgcolor="rgba(13,20,38,0.7)",
        font=dict(
            family="Arial",
            size=13,
            color="#FFFFFF"
        ),
        title=dict(
            font=dict(
                size=19,
                color="#FFFFFF"
            ),
            x=0.03
        ),
        xaxis=dict(
            title_font=dict(color="#FFFFFF"),
            tickfont=dict(color="#E2E8F0"),
            gridcolor="rgba(148,163,184,0.2)"
        ),
        yaxis=dict(
            title_font=dict(color="#FFFFFF"),
            tickfont=dict(color="#E2E8F0"),
            gridcolor="rgba(148,163,184,0.2)"
        ),
        legend=dict(
            font=dict(color="#FFFFFF"),
            title_font=dict(color="#FFFFFF"),
            bgcolor="rgba(15,23,42,0.8)"
        ),
        hoverlabel=dict(
            bgcolor="#1E293B",
            bordercolor="#818CF8",
            font=dict(color="#FFFFFF", size=13)
        ),
        margin=dict(l=15, r=20, t=65, b=35),
        height=height
    )

    return fig


# ============================================================
# 4. YOUTUBE CATEGORY NAMES
# ============================================================

@st.cache_data(ttl=86400, show_spinner=False)
def get_video_categories(region_code):

    if not YOUTUBE_API_KEY:
        return {}

    youtube = build(
        "youtube",
        "v3",
        developerKey=YOUTUBE_API_KEY
    )

    response = youtube.videoCategories().list(
        part="snippet",
        regionCode=region_code
    ).execute()

    category_map = {}

    for item in response.get("items", []):

        category_id = str(item["id"])
        category_name = item["snippet"]["title"]

        category_map[category_id] = category_name

    return category_map


# ============================================================
# 5. FETCH COUNTRY VIDEOS
# ============================================================

@st.cache_data(ttl=900, show_spinner=False)
def fetch_country_data(region_code):

    return fetch_region_videos(region_code)


# ============================================================
# 6. HEADER
# ============================================================

st.caption("YOUTUBE DATA INTELLIGENCE")

st.title("▶ YouTube Analytics")

st.write(
    "Discover popular videos, analyze audience engagement "
    "and explore content trends across countries."
)

st.divider()


# ============================================================
# 7. SIDEBAR
# ============================================================

st.sidebar.title("▶ TrendScope")
st.sidebar.caption("YOUTUBE ANALYTICS PLATFORM")

st.sidebar.divider()

st.sidebar.subheader("🌍 Explore by Country")

country_names = list(COUNTRIES.keys())

selected_country = st.sidebar.selectbox(
    "Select a country",
    country_names,
    index=0
)

region_code = COUNTRIES[selected_country]

st.sidebar.caption(f"Region Code: {region_code}")

st.sidebar.divider()

st.sidebar.subheader("🔎 Search")

search = st.sidebar.text_input(
    "Search video title",
    placeholder="Enter video title..."
)

refresh_clicked = st.sidebar.button(
    "🔄 Refresh Latest Data",
    use_container_width=True
)

if refresh_clicked:

    fetch_country_data.clear()
    get_video_categories.clear()

    st.rerun()

st.sidebar.divider()

st.sidebar.subheader("Data Sources")

st.sidebar.caption("YouTube Data API v3")
st.sidebar.caption("MongoDB Atlas")
st.sidebar.caption("Python ETL Pipeline")


# ============================================================
# 8. COUNTRY INFORMATION
# ============================================================

st.subheader(f"🌎 Currently Exploring: {selected_country}")

st.caption(
    f"Region: {region_code} | YouTube Most Popular Chart"
)


# ============================================================
# 9. FETCH DATA
# ============================================================

try:

    with st.spinner(
        f"Fetching popular videos for {selected_country}..."
    ):

        df = fetch_country_data(region_code)

except Exception as e:

    st.error(f"Unable to fetch videos: {e}")

    st.info(
        "Please check your YouTube API key, API quota "
        "and MongoDB connection."
    )

    st.stop()


if df is None or df.empty:

    st.warning("No videos were returned for this country.")
    st.stop()


# ============================================================
# 10. FETCH OFFICIAL CATEGORY NAMES
# ============================================================

try:

    with st.spinner("Loading video category names..."):

        category_map = get_video_categories(region_code)

except Exception as e:

    category_map = {}

    st.warning(
        "Official category names could not be loaded. "
        "Category IDs will be displayed where available."
    )


# ============================================================
# 11. DATA CLEANING
# ============================================================

df = df.copy()

required_columns = [
    "video_id",
    "title",
    "channel",
    "views",
    "likes",
    "comments"
]

for column in required_columns:

    if column not in df.columns:

        st.error(f"Missing required column: {column}")
        st.stop()


# Numeric conversion

for column in ["views", "likes", "comments"]:

    df[column] = pd.to_numeric(
        df[column],
        errors="coerce"
    ).fillna(0)


# Date conversion

for column in ["publishedAt", "fetchedAt"]:

    if column in df.columns:

        df[column] = pd.to_datetime(
            df[column],
            errors="coerce",
            utc=True
        )


# Remove duplicate videos

df = df.drop_duplicates(
    subset=["video_id"]
)


# Category ID to category name

if "category" not in df.columns:

    df["category"] = None

df["category"] = df["category"].astype("string")

df["category_name"] = df["category"].map(category_map)

df["category_name"] = df["category_name"].fillna(
    df["category"].apply(
        lambda value:
            f"Category {value}"
            if pd.notna(value) and str(value) != ""
            else "Uncategorized"
    )
)


# ============================================================
# 12. SEARCH FILTER
# ============================================================

filtered_df = df.copy()

if search:

    filtered_df = filtered_df[
        filtered_df["title"].str.contains(
            search,
            case=False,
            na=False
        )
    ]


# ============================================================
# 13. CATEGORY FILTER
# ============================================================

st.sidebar.subheader("📂 Content Categories")

available_categories = sorted(
    filtered_df["category_name"].dropna().unique().tolist()
)

selected_categories = st.sidebar.multiselect(
    "Choose categories",
    available_categories,
    default=available_categories
)

filtered_df = filtered_df[
    filtered_df["category_name"].isin(selected_categories)
]


if filtered_df.empty:

    st.warning("No videos match your selected filters.")
    st.stop()


# ============================================================
# 14. PERFORMANCE OVERVIEW
# ============================================================

st.divider()

st.header("📊 Performance Overview")

st.caption(
    f"Video performance for {selected_country}"
)

total_videos = len(filtered_df)

total_views = int(filtered_df["views"].sum())

total_likes = int(filtered_df["likes"].sum())

total_comments = int(filtered_df["comments"].sum())

k1, k2, k3, k4 = st.columns(4)

k1.metric(
    "🎬 Total Videos",
    f"{total_videos:,}"
)

k2.metric(
    "👁 Total Views",
    f"{total_views:,}"
)

k3.metric(
    "👍 Total Likes",
    f"{total_likes:,}"
)

k4.metric(
    "💬 Total Comments",
    f"{total_comments:,}"
)


# ============================================================
# 15. CHANNEL FILTER
# ============================================================

st.divider()

st.header("📺 Channel Analysis")

channels = sorted(
    filtered_df["channel"].dropna().unique().tolist()
)

selected_channel = st.selectbox(
    "Filter by channel",
    ["All Channels"] + channels
)

if selected_channel != "All Channels":

    filtered_df = filtered_df[
        filtered_df["channel"] == selected_channel
    ]


if filtered_df.empty:

    st.warning("No videos available for this channel.")
    st.stop()


# ============================================================
# 16. TOP 10 VIDEOS TABLE
# ============================================================

st.divider()

st.header("🔥 Most Viewed Videos")

top10 = filtered_df.sort_values(
    "views",
    ascending=False
).head(10)

display_df = top10[
    [
        "title",
        "channel",
        "category_name",
        "views",
        "likes",
        "comments"
    ]
].rename(
    columns={
        "title": "Video Title",
        "channel": "Channel",
        "category_name": "Category",
        "views": "Views",
        "likes": "Likes",
        "comments": "Comments"
    }
)

st.dataframe(
    display_df,
    use_container_width=True,
    hide_index=True,
    height=400
)


# ============================================================
# 17. VIDEO GALLERY
# ============================================================

st.divider()

st.header("🎥 Explore Popular Videos")

st.caption(
    "Browse videos with thumbnails, categories and engagement statistics."
)

gallery = filtered_df.sort_values(
    "views",
    ascending=False
).head(30)


for start in range(0, len(gallery), 3):

    video_columns = st.columns(3)

    batch = gallery.iloc[start:start + 3]

    for col, (_, row) in zip(video_columns, batch.iterrows()):

        with col:

            with st.container(border=True):

                thumbnail = row.get("thumbnail")

                if isinstance(thumbnail, str) and thumbnail.strip():

                    st.image(
                        thumbnail,
                        use_container_width=True
                    )

                else:

                    st.info("Thumbnail unavailable")

                st.markdown(f"**{row['title']}**")

                st.caption(f"📺 {row['channel']}")

                st.info(
                    f"📂 Category: {row['category_name']}"
                )

                st.caption(
                    f"👁 {int(row['views']):,} views  |  "
                    f"👍 {int(row['likes']):,} likes  |  "
                    f"💬 {int(row['comments']):,} comments"
                )

                video_url = row.get("videoUrl")

                if not isinstance(video_url, str) or not video_url.strip():

                    video_url = (
                        f"https://www.youtube.com/watch?v={row['video_id']}"
                    )

                st.link_button(
                    "▶ Watch on YouTube",
                    video_url,
                    use_container_width=True
                )


# ============================================================
# 18. PERFORMANCE ANALYTICS
# ============================================================

st.divider()

st.header("📈 Performance Analytics")

st.caption(
    "Understand video reach, audience engagement "
    "and content performance."
)

chart1, chart2 = st.columns(2)


# Top 10 video views

with chart1:

    bar_data = top10.sort_values(
        "views",
        ascending=True
    )

    fig1 = px.bar(
        bar_data,
        x="views",
        y="title",
        orientation="h",
        color="category_name",
        title="Top 10 Videos by Views",
        labels={
            "views": "Total Views",
            "title": "Video Title",
            "category_name": "Category"
        },
        color_discrete_sequence=px.colors.qualitative.Bold
    )

    fig1.update_traces(
        hovertemplate=(
            "<b>%{y}</b><br>"
            "Views: %{x:,}<br>"
            "Category: %{fullData.name}"
            "<extra></extra>"
        )
    )

    fig1 = style_chart(fig1, 500)

    st.plotly_chart(
        fig1,
        use_container_width=True
    )


# Views vs likes

with chart2:

    fig2 = px.scatter(
        filtered_df,
        x="views",
        y="likes",
        size="comments",
        color="category_name",
        hover_name="title",
        title="Views vs Likes by Category",
        labels={
            "views": "Total Views",
            "likes": "Total Likes",
            "comments": "Comments",
            "category_name": "Category"
        },
        color_discrete_sequence=px.colors.qualitative.Bold
    )

    fig2.update_traces(
        marker=dict(
            opacity=0.9,
            line=dict(
                width=1,
                color="#FFFFFF"
            )
        )
    )

    fig2 = style_chart(fig2, 500)

    st.plotly_chart(
        fig2,
        use_container_width=True
    )


# ============================================================
# 19. CATEGORY DISTRIBUTION
# ============================================================

st.divider()

st.header("📂 Content Category Distribution")

st.caption(
    "Explore the distribution and performance of different content categories."
)


category_summary = (
    filtered_df.groupby("category_name")
    .agg(
        video_count=("video_id", "count"),
        total_views=("views", "sum"),
        total_likes=("likes", "sum"),
        total_comments=("comments", "sum")
    )
    .reset_index()
    .sort_values("video_count", ascending=False)
)


cat1, cat2 = st.columns(2)


# Category pie chart

with cat1:

    fig3 = px.pie(
        category_summary,
        names="category_name",
        values="video_count",
        hole=0.5,
        title="Video Share by Category",
        color_discrete_sequence=px.colors.qualitative.Bold
    )

    fig3.update_traces(
        textposition="inside",
        textinfo="label+percent",
        textfont=dict(
            color="#FFFFFF",
            size=13
        ),
        marker=dict(
            line=dict(
                color="#0B1220",
                width=2
            )
        ),
        hovertemplate=(
            "<b>%{label}</b><br>"
            "Videos: %{value}<br>"
            "Share: %{percent}"
            "<extra></extra>"
        )
    )

    fig3 = style_chart(fig3, 480)

    st.plotly_chart(
        fig3,
        use_container_width=True
    )


# Category views chart

with cat2:

    category_views = category_summary.sort_values(
        "total_views",
        ascending=True
    )

    fig4 = px.bar(
        category_views,
        x="total_views",
        y="category_name",
        orientation="h",
        color="category_name",
        title="Total Views by Category",
        labels={
            "total_views": "Total Views",
            "category_name": "Category"
        },
        color_discrete_sequence=px.colors.qualitative.Bold
    )

    fig4.update_traces(
        texttemplate="%{x:,.0f}",
        textposition="outside",
        textfont=dict(
            color="#FFFFFF",
            size=11
        ),
        cliponaxis=False
    )

    fig4 = style_chart(fig4, 480)

    fig4.update_layout(
        showlegend=False,
        margin=dict(l=15, r=65, t=65, b=30)
    )

    st.plotly_chart(
        fig4,
        use_container_width=True
    )


# ============================================================
# 20. CATEGORY SUMMARY TABLE
# ============================================================

st.subheader("📋 Category Performance Summary")

category_display = category_summary.rename(
    columns={
        "category_name": "Category",
        "video_count": "Number of Videos",
        "total_views": "Total Views",
        "total_likes": "Total Likes",
        "total_comments": "Total Comments"
    }
)

st.dataframe(
    category_display,
    use_container_width=True,
    hide_index=True
)


# ============================================================
# 21. FOOTER
# ============================================================

st.divider()

st.markdown("### ▶ TrendScope | YouTube Analytics")

st.caption(
    "Powered by Python · Streamlit · YouTube Data API · MongoDB Atlas"
)

st.caption(
    "Explore trends. Understand engagement. Discover insights."
)

if "fetchedAt" in df.columns:

    last_updated = df["fetchedAt"].max()

    if pd.notna(last_updated):

        st.caption(
            f"🕒 Last data fetched: {last_updated}"
        )
