import os
import re
import json
from datetime import datetime, timezone

from googleapiclient.discovery import build
from googleapiclient.errors import HttpError


# ============================================================
# CONFIGURATION
# ============================================================

API_KEY = os.getenv("YOUTUBE_API_KEY")

CHANNEL_ID = "UCB8v-d3JNdKsaZTFjK2DKTw"

YEARS = ["2023", "2024", "2025"]

OUTPUT_FILE = "roscon_india_videos.json"

CATEGORIES = {
    "talks": re.compile(r"\btalks?\b", re.IGNORECASE),
    "keynotes": re.compile(r"\bkeynotes?\b", re.IGNORECASE),
    "panel_discussions": re.compile(
        r"\bpanel discussions?\b",
        re.IGNORECASE
    )
}


# ============================================================
# INITIALIZATION
# ============================================================

if not API_KEY:
    raise RuntimeError(
        "YOUTUBE_API_KEY environment variable is not set."
    )

youtube = build(
    "youtube",
    "v3",
    developerKey=API_KEY
)


# ============================================================
# PLAYLIST DISCOVERY
# ============================================================

def get_channel_playlists():
    """
    Fetch all public playlists available on the ROSCon India
    YouTube channel.
    """

    playlists = []
    next_page_token = None

    while True:
        response = youtube.playlists().list(
            part="snippet,contentDetails",
            channelId=CHANNEL_ID,
            maxResults=50,
            pageToken=next_page_token
        ).execute()

        playlists.extend(response.get("items", []))

        next_page_token = response.get("nextPageToken")

        if not next_page_token:
            break

    return playlists


# ============================================================
# PLAYLIST CLASSIFICATION
# ============================================================

def classify_playlist(playlist_title):
    """
    Identify the conference year and category from the
    dedicated playlist title.

    General event playlists such as
    'Your Videos of ROSCon India 2023!' are ignored.
    """

    title = playlist_title.strip()

    # Ignore general event playlists.
    if re.search(
        r"your videos of roscon india",
        title,
        re.IGNORECASE
    ):
        return None, None

    year = None

    for supported_year in YEARS:
        if supported_year in title:
            year = supported_year
            break

    if not year:
        return None, None

    category = None

    for category_name, pattern in CATEGORIES.items():
        if pattern.search(title):
            category = category_name
            break

    if not category:
        return None, None

    return year, category


# ============================================================
# PLAYLIST VIDEO EXTRACTION
# ============================================================

def get_playlist_videos(playlist_id, playlist_title):
    """
    Fetch every playlist item.

    Do not silently skip entries without a video ID.
    Preserve private, deleted and unidentified entries
    in the output JSON.
    """

    videos = []
    next_page_token = None

    stats = {
        "playlist_items": 0,
        "video_id_present": 0,
        "missing_video_id": 0,
        "private": 0,
        "deleted": 0,
        "unknown": 0,
        "listed": 0
    }

    while True:
        response = youtube.playlistItems().list(
            part="snippet,contentDetails",
            playlistId=playlist_id,
            maxResults=50,
            pageToken=next_page_token
        ).execute()

        for item in response.get("items", []):

            stats["playlist_items"] += 1

            snippet = item.get("snippet", {})
            content_details = item.get("contentDetails", {})

            resource_id = snippet.get("resourceId", {})

            # Video ID may be present in either location.
            video_id = (
                content_details.get("videoId")
                or resource_id.get("videoId")
            )

            title = snippet.get("title", "Unknown title")
            title_lower = title.strip().lower()

            # Identify unavailable entries using the
            # placeholder titles returned by YouTube.
            if title_lower == "private video":
                availability = "private"
                stats["private"] += 1

            elif title_lower == "deleted video":
                availability = "deleted"
                stats["deleted"] += 1

            elif not video_id:
                availability = "unknown"
                stats["unknown"] += 1

            else:
                # A video ID exists, but this API call alone
                # does not independently verify public access.
                availability = "listed"
                stats["listed"] += 1

            if video_id:
                stats["video_id_present"] += 1
            else:
                stats["missing_video_id"] += 1

            thumbnails = snippet.get("thumbnails", {})

            thumbnail = (
                thumbnails.get("high", {}).get("url")
                or thumbnails.get("medium", {}).get("url")
                or thumbnails.get("default", {}).get("url")
            )

            video = {
                "playlist_item_id": item.get("id"),
                "video_id": video_id,
                "title": title,
                "description": snippet.get("description", ""),
                "thumbnail": thumbnail,
                "video_url": (
                    f"https://www.youtube.com/watch?v={video_id}"
                    if video_id else None
                ),
                "published_at": snippet.get("publishedAt"),
                "playlist_id": playlist_id,
                "playlist_title": playlist_title,
                "availability": availability
            }

            videos.append(video)

        next_page_token = response.get("nextPageToken")

        if not next_page_token:
            break

    return videos, stats


# ============================================================
# DEDUPLICATION
# ============================================================

def remove_duplicates(videos):
    """
    Remove duplicate records with the same valid video ID.

    Entries without video IDs are retained because they
    may represent different private/deleted playlist items.
    """

    unique_videos = []
    seen_video_ids = set()

    for video in videos:

        video_id = video.get("video_id")

        if video_id:
            if video_id in seen_video_ids:
                continue

            seen_video_ids.add(video_id)

        unique_videos.append(video)

    return unique_videos


# ============================================================
# MAIN EXTRACTION
# ============================================================

def main():

    print("=" * 65)
    print("ROSCon India Video Archive - YouTube Extraction")
    print("=" * 65)

    print("\nFetching channel playlists...")

    playlists = get_channel_playlists()

    print(f"Total channel playlists discovered: {len(playlists)}")

    # Initialize JSON structure.
    archive = {
        "channel": "ROSCon India",
        "channel_id": CHANNEL_ID,
        "generated_at": datetime.now(
            timezone.utc
        ).isoformat(),
        "years": {},
        "playlist_diagnostics": []
    }

    for year in YEARS:
        archive["years"][year] = {
            "talks": [],
            "keynotes": [],
            "panel_discussions": []
        }

    # Process dedicated playlists only.
    for playlist in playlists:

        playlist_id = playlist.get("id")

        snippet = playlist.get("snippet", {})
        content_details = playlist.get("contentDetails", {})

        playlist_title = snippet.get("title", "Unknown playlist")

        year, category = classify_playlist(playlist_title)

        if not year or not category:
            print(f"\n[IGNORED] {playlist_title}")
            continue

        expected_item_count = content_details.get("itemCount")

        print(f"\n[PROCESSING] {playlist_title}")
        print(f"  Year: {year}")
        print(f"  Category: {category}")
        print(f"  YouTube reported item count: {expected_item_count}")

        playlist_videos, stats = get_playlist_videos(
            playlist_id,
            playlist_title
        )

        archive["years"][year][category].extend(playlist_videos)

        # Store diagnostics for this playlist.
        diagnostic = {
            "playlist_id": playlist_id,
            "playlist_title": playlist_title,
            "year": year,
            "category": category,
            "youtube_reported_item_count": expected_item_count,
            **stats
        }

        archive["playlist_diagnostics"].append(diagnostic)

        print(f"  Items fetched: {stats['playlist_items']}")
        print(f"  Items with video ID: {stats['video_id_present']}")
        print(f"  Missing video IDs: {stats['missing_video_id']}")
        print(f"  Private placeholders: {stats['private']}")
        print(f"  Deleted placeholders: {stats['deleted']}")
        print(f"  Unknown entries: {stats['unknown']}")

    # Deduplicate each year/category.
    for year in YEARS:

        for category in CATEGORIES:

            archive["years"][year][category] = remove_duplicates(
                archive["years"][year][category]
            )

    # Write JSON output.
    with open(OUTPUT_FILE, "w", encoding="utf-8") as json_file:

        json.dump(
            archive,
            json_file,
            indent=4,
            ensure_ascii=False
        )

    # ========================================================
    # FINAL SUMMARY
    # ========================================================

    print("\n")
    print("=" * 65)
    print("EXTRACTION SUMMARY")
    print("=" * 65)

    grand_total = 0

    for year in YEARS:

        print(f"\nROSCon India {year}")

        year_total = 0

        for category in CATEGORIES:

            count = len(
                archive["years"][year][category]
            )

            year_total += count

            print(f"  {category}: {count}")

        print(f"  Total: {year_total}")

        grand_total += year_total

    print("\n" + "-" * 65)
    print(f"Total video records: {grand_total}")

    print("\nPlaylist diagnostics:")

    for diagnostic in archive["playlist_diagnostics"]:

        print(
            f"  {diagnostic['playlist_title']}: "
            f"reported={diagnostic['youtube_reported_item_count']}, "
            f"fetched={diagnostic['playlist_items']}, "
            f"missing_IDs={diagnostic['missing_video_id']}"
        )

    print("\nJSON output generated:")
    print(f"  {OUTPUT_FILE}")

    print("\nExtraction completed successfully.")
    print("=" * 65)


# ============================================================
# ENTRY POINT
# ============================================================

if __name__ == "__main__":

    try:
        main()

    except HttpError as error:
        print("\nYouTube API error:")
        print(error)

    except Exception as error:
        print("\nExtraction failed:")
        print(error)
