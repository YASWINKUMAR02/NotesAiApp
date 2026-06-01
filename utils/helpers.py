"""General helper functions used across the Streamlit application."""

from __future__ import annotations

import json
import math
import re
from collections import Counter
from datetime import datetime
from pathlib import Path
from typing import Any
from urllib.parse import parse_qs, urlparse

import requests


PROJECT_ROOT = Path(__file__).resolve().parents[1]
HISTORY_FILE = PROJECT_ROOT / "sample_output" / "notes_history.json"


YOUTUBE_ID_PATTERN = re.compile(r"^[A-Za-z0-9_-]{11}$")


def extract_video_id(url_or_id: str) -> str | None:
    """Extract a YouTube video ID from common URL formats or a raw ID."""

    value = (url_or_id or "").strip()
    if YOUTUBE_ID_PATTERN.match(value):
        return value

    parsed_url = urlparse(value)

    if parsed_url.netloc in {"youtu.be", "www.youtu.be"}:
        video_id = parsed_url.path.strip("/")
        return video_id if YOUTUBE_ID_PATTERN.match(video_id) else None

    if "youtube.com" in parsed_url.netloc:
        query_video_id = parse_qs(parsed_url.query).get("v", [None])[0]
        if query_video_id and YOUTUBE_ID_PATTERN.match(query_video_id):
            return query_video_id

        path_parts = [part for part in parsed_url.path.split("/") if part]
        for marker in ("embed", "shorts", "live"):
            if marker in path_parts:
                index = path_parts.index(marker)
                if len(path_parts) > index + 1:
                    candidate = path_parts[index + 1]
                    return candidate if YOUTUBE_ID_PATTERN.match(candidate) else None

    return None


def seconds_to_timestamp(seconds: float | int) -> str:
    """Convert seconds to a readable timestamp such as 02:15 or 01:04:30."""

    total_seconds = max(0, int(seconds))
    hours = total_seconds // 3600
    minutes = (total_seconds % 3600) // 60
    secs = total_seconds % 60

    if hours:
        return f"{hours:02d}:{minutes:02d}:{secs:02d}"
    return f"{minutes:02d}:{secs:02d}"


def format_duration(seconds: int | None) -> str:
    """Format a video duration value for preview cards."""

    if not seconds:
        return "Duration unavailable"
    return seconds_to_timestamp(seconds)


def clean_text(text: str) -> str:
    """Normalize transcript text while keeping the original meaning intact."""

    text = re.sub(r"\s+", " ", text or "")
    return text.strip()


def count_words(text: str) -> int:
    """Count words in a human-friendly way."""

    return len(re.findall(r"\b[\w'-]+\b", text or ""))


def estimate_reading_time(text: str, words_per_minute: int = 200) -> int:
    """Estimate reading time in minutes."""

    words = count_words(text)
    return max(1, math.ceil(words / words_per_minute))


def extract_keywords(text: str, limit: int = 12) -> list[str]:
    """Extract important keywords with a lightweight frequency approach."""

    stop_words = {
        "about", "after", "again", "also", "because", "been", "before", "being",
        "between", "could", "does", "during", "each", "from", "have", "into",
        "just", "like", "more", "most", "other", "over", "same", "some", "such",
        "than", "that", "their", "there", "these", "they", "this", "through",
        "very", "what", "when", "where", "which", "while", "will", "with", "would",
        "your", "அது", "ஒரு", "இந்த", "और", "यह", "कि", "है", "के", "में",
    }
    words = re.findall(r"[A-Za-zÀ-ÿ\u0900-\u097F\u0B80-\u0BFF][\wÀ-ÿ\u0900-\u097F\u0B80-\u0BFF-]{2,}", text.lower())
    filtered_words = [word for word in words if word not in stop_words]
    return [word.title() for word, _ in Counter(filtered_words).most_common(limit)]


def build_topic_list(keywords: list[str], limit: int = 6) -> list[str]:
    """Create a simple topic list from top keywords."""

    return keywords[:limit]


def fetch_video_title(video_id: str) -> str:
    """Fetch the public video title using YouTube's oEmbed endpoint."""

    try:
        response = requests.get(
            "https://www.youtube.com/oembed",
            params={"url": f"https://www.youtube.com/watch?v={video_id}", "format": "json"},
            timeout=8,
        )
        response.raise_for_status()
        return response.json().get("title", "YouTube Video")
    except requests.RequestException:
        return "YouTube Video"


def get_thumbnail_url(video_id: str) -> str:
    """Return a reliable public YouTube thumbnail URL."""

    return f"https://img.youtube.com/vi/{video_id}/hqdefault.jpg"


def fetch_video_metadata(video_id: str) -> dict[str, str]:
    """Fetch title, thumbnail, and duration for the live preview card."""

    metadata = {
        "title": fetch_video_title(video_id),
        "thumbnail_url": get_thumbnail_url(video_id),
        "duration": "Duration unavailable",
    }

    try:
        from pytube import YouTube

        video = YouTube(f"https://www.youtube.com/watch?v={video_id}")
        metadata["title"] = video.title or metadata["title"]
        metadata["thumbnail_url"] = video.thumbnail_url or metadata["thumbnail_url"]
        metadata["duration"] = format_duration(video.length)
    except Exception:
        pass

    return metadata


def load_history() -> list[dict[str, Any]]:
    """Load previously generated notes from local JSON storage."""

    if not HISTORY_FILE.exists():
        return []

    try:
        return json.loads(HISTORY_FILE.read_text(encoding="utf-8"))
    except (json.JSONDecodeError, OSError):
        return []


def save_history_entry(entry: dict[str, Any]) -> None:
    """Save one generated note entry while keeping the newest items first."""

    HISTORY_FILE.parent.mkdir(parents=True, exist_ok=True)
    history = load_history()
    history.insert(0, {**entry, "created_at": datetime.now().isoformat(timespec="seconds")})
    HISTORY_FILE.write_text(json.dumps(history[:25], indent=2, ensure_ascii=False), encoding="utf-8")
