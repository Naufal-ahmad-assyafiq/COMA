from googleapiclient.discovery import build
from googleapiclient.errors import HttpError
from urllib.parse import urlparse, parse_qs
import re


# Membuat koneksi ke YouTube API
def create_youtube_client(api_key):
    return build(
        "youtube",
        "v3",
        developerKey=api_key,
        cache_discovery=False
    )


# Validasi API Key
def validate_api_key(api_key):
    if not api_key or not api_key.strip():
        return {
            "success": False,
            "message": "API Key tidak boleh kosong."
        }

    try:
        youtube = create_youtube_client(api_key.strip())

        youtube.videos().list(
            part="id",
            id="jNQXAC9IVRw"
        ).execute()

        return {
            "success": True,
            "message": "YouTube API berhasil terhubung."
        }

    except HttpError as error:
        status = error.resp.status

        if status == 400:
            message = "API Key atau permintaan tidak valid."
        elif status == 403:
            message = "Periksa izin, aktivasi, dan kuota API."
        elif status == 429:
            message = "Batas permintaan API tercapai."
        else:
            message = f"Terjadi kesalahan API (HTTP {status})."

        return {
            "success": False,
            "message": message
        }

    except Exception:
        return {
            "success": False,
            "message": "Gagal terhubung ke YouTube API."
        }


# Mengambil Video ID dari link YouTube
def extract_video_id(url):
    url = url.strip()

    if re.fullmatch(r"[A-Za-z0-9_-]{11}", url):
        return url

    parsed_url = urlparse(url)
    hostname = parsed_url.hostname
    video_id = None

    if hostname == "youtu.be":
        video_id = parsed_url.path.strip("/").split("/")[0]

    elif hostname in [
        "youtube.com",
        "www.youtube.com",
        "m.youtube.com"
    ]:
        if parsed_url.path == "/watch":
            video_id = parse_qs(
                parsed_url.query
            ).get("v", [None])[0]

        elif parsed_url.path.startswith(
            ("/shorts/", "/live/", "/embed/")
        ):
            video_id = parsed_url.path.split("/")[2]

    if video_id and re.fullmatch(
        r"[A-Za-z0-9_-]{11}", video_id
    ):
        return video_id

    return None


# Mengambil informasi video
def get_video_info(youtube, video_id):
    response = youtube.videos().list(
        part="snippet,statistics",
        id=video_id
    ).execute()

    if not response["items"]:
        raise ValueError("Video tidak ditemukan.")

    video = response["items"][0]

    return {
        "title": video["snippet"]["title"],
        "channel": video["snippet"]["channelTitle"],
        "views": int(
            video["statistics"].get("viewCount", 0)
        ),
        "total_comments": int(
            video["statistics"].get("commentCount", 0)
        )
    }


# Mengambil komentar YouTube
def fetch_comments(api_key, video_url, max_comments=100):
    video_id = extract_video_id(video_url)

    if not video_id:
        raise ValueError("Link YouTube tidak valid.")

    if not 1 <= max_comments <= 5000:
        raise ValueError(
            "Jumlah komentar harus antara 1 dan 5000."
        )

    youtube = create_youtube_client(api_key)
    video_info = get_video_info(youtube, video_id)

    comments = []
    next_page_token = None

    while len(comments) < max_comments:
        remaining = max_comments - len(comments)

        response = youtube.commentThreads().list(
            part="snippet",
            videoId=video_id,
            maxResults=min(100, remaining),
            pageToken=next_page_token,
            textFormat="plainText",
            order="time"
        ).execute()

        for item in response.get("items", []):
            snippet = item["snippet"][
                "topLevelComment"
            ]["snippet"]

            comments.append({
                "comment": snippet["textDisplay"],
                "likes": snippet.get("likeCount", 0),
                "published_at": snippet["publishedAt"]
            })

        next_page_token = response.get("nextPageToken")

        if not next_page_token:
            break

    return {
        "video_info": video_info,
        "comments": comments,
        "total_fetched": len(comments)
    }