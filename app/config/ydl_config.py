import os

# yt-dlp settings. Keep the default format compatible with direct MP4 downloads;
# yt-dlp can fall back to another best format when a progressive MP4 is unavailable.
YDL_OPTS = {
    "format": "best[ext=mp4]/best",
    "outtmpl": "%(title).180B-%(id)s.%(ext)s",
    "quiet": True,
    "no_warnings": True,
    "noplaylist": True,
    "http_headers": {
        "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 Chrome/120.0 Safari/537.36"
    },
    "nocheckcertificate": False,
    "socket_timeout": 20,
    "retries": 2,
    "fragment_retries": 2,
    "restrictfilenames": True,
}

YDL_OPTS_TIKTOK = {
    **YDL_OPTS,
    "http_headers": {
        **YDL_OPTS["http_headers"],
        "Accept-Language": "en-US,en;q=0.9",
        "Referer": "https://www.tiktok.com/",
        "Origin": "https://www.tiktok.com",
    },
}

# Vercel functions may only write to /tmp. Local development keeps the old folder.
PATH = "/tmp/Content_download" if os.environ.get("VERCEL") else "./Content_download"
