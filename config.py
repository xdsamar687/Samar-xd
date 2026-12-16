# ========================================================== 
# Copyright (c) 2026 ArtistBots
# All Rights Reserved.
#
# Project      : ArtistBots API Telegram Music Bot
# Powered By   : Artist 
# Type         : API Based Telegram Music Bot
#
# Bot          : @ArtistApibot
# Channel      : https://t.me/artistbots
# GitHub       : https://github.com/elevenyts/ArtistMusic
#
# Unauthorized copying, modification, or redistribution
# of this source code without permission is prohibited.
# ==========================================================
import random
from os import getenv
from typing import List
from urllib.parse import urlparse
from dotenv import load_dotenv

load_dotenv()

# ----------------------------------------------------------
# Media link support for START_IMG / PING_IMG / ADD_IMG / RADIO_IMG / DEFAULT_THUMB
# Any of these can be a direct link (or file_id / local path) to:
#   photo     : jpg, jpeg, png, webp, bmp, heic, jfif
#   animation : gif, mp4, gifv (auto -> mp4), apng
#   video     : webm, mov, mkv, avi, m4v
#   svg       : svg (Telegram can't show svg as photo, so it is sent as a file)
# Query strings / #fragments (e.g. ".../a.gif?width=500") are handled.
# ----------------------------------------------------------
PHOTO_EXT = (".jpg", ".jpeg", ".jfif", ".png", ".webp", ".bmp", ".heic")
ANIMATION_EXT = (".gif", ".mp4", ".gifv", ".apng")
VIDEO_EXT = (".webm", ".mov", ".mkv", ".avi", ".m4v")
SVG_EXT = (".svg", ".svgz")


def normalize_media(url: str) -> str:
    """Trim spaces/quotes and turn imgur-style ``.gifv`` links into ``.mp4``."""
    url = (url or "").strip().strip("\"'")
    try:
        parsed = urlparse(url)
        if parsed.path.lower().endswith(".gifv"):
            url = parsed._replace(path=parsed.path[:-5] + ".mp4").geturl()
    except Exception:
        pass
    return url


_media_state: dict = {}


def pick_media(urls: List[str], fallback: str = "", key: str = "default") -> str:
    """Random media link, but NO repeats until all links have been shown.

    Every variable (key) has its own shuffled round: all URLs are shown once
    before the next shuffle, and the first URL of a new round is never the
    last URL of the previous round (no back-to-back repeat).
    """
    urls = [normalize_media(u) for u in urls if u and u.strip()]
    if not urls:
        return fallback
    if len(urls) == 1:
        return urls[0]
    state = _media_state.setdefault(key, {"queue": [], "last": None, "src": None})
    if state["src"] != urls:  # URL list changed -> reset the round
        state.update(queue=[], src=list(urls))
    if not state["queue"]:
        queue = list(urls)
        random.shuffle(queue)
        if queue[0] == state["last"]:
            queue.append(queue.pop(0))
        state["queue"] = queue
    state["last"] = state["queue"].pop(0)
    return state["last"]


def env_media_list(name: str, defaults: List[str]) -> List[str]:
    """Read comma/space separated URLs from env var ``name`` or use ``defaults``."""
    raw = getenv(name, "")
    items = [u for u in raw.replace(",", " ").split() if u]
    return items or list(defaults)


def media_kind(media) -> str:
    """Return "photo", "animation", "video" or "svg" for a link / path."""
    if not isinstance(media, str):
        return "photo"
    try:
        path = urlparse(media).path.lower()
    except Exception:
        path = media.lower()
    if path.endswith(SVG_EXT):
        return "svg"
    if path.endswith(ANIMATION_EXT):
        return "animation"
    if path.endswith(VIDEO_EXT):
        return "video"
    return "photo"


class Config:
    def __init__(self):
        # Telegram API
        self.API_ID: int = int(getenv("API_ID", "29308061"))
        self.API_HASH: str = getenv("API_HASH", "")
        self.BOT_TOKEN: str = getenv("BOT_TOKEN", "")
        self.LOGGER_ID: int = int(getenv("LOGGER_ID", "0"))
        self.OWNER_ID: int = int(getenv("OWNER_ID", "0"))

        # Database
        self.MONGO_URL: str = getenv("MONGO_DB_URI", "")

        # Limits
        self.DURATION_LIMIT: int = int(getenv("DURATION_LIMIT", "300")) * 60
        self.QUEUE_LIMIT: int = int(getenv("QUEUE_LIMIT", "30"))
        self.PLAYLIST_LIMIT: int = int(getenv("PLAYLIST_LIMIT", "20"))

        # Assistant Sessions @stringenbot
        self.SESSION1: str = getenv("STRING_SESSION", "")
        self.SESSION2: str = getenv("STRING_SESSION2", "")
        self.SESSION3: str = getenv("STRING_SESSION3", "")

        # Support Links
        self.SUPPORT_CHANNEL: str = getenv("SUPPORT_CHANNEL", "https://t.me/GIRLS_BOYS_DP_STYLISH")
        self.SUPPORT_CHAT: str = getenv("SUPPORT_CHAT", "https://t.me/SMART_MUSIC_SUPPORT")

        # Excluded Chats
        self.EXCLUDED_CHATS: List[int] = self._parse_excluded_chats()
2026

    def _parse_excluded_chats(self) -> List[int]:
        """Parse comma- or space-separated Telegram chat IDs."""
        raw = getenv("EXCLUDED_CHATS", "")
        chat_ids: List[int] = []
        for item in raw.replace(",", " ").split():
            try:
                chat_ids.append(int(item))
            except (TypeError, ValueError):
                continue
        return chat_ids
