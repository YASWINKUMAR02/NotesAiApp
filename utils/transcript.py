"""Transcript fetching utilities for YouTube videos."""

from __future__ import annotations

from dataclasses import dataclass

from youtube_transcript_api import YouTubeTranscriptApi
from youtube_transcript_api._errors import (
    IpBlocked,
    NoTranscriptFound,
    RequestBlocked,
    TranscriptsDisabled,
    YouTubeRequestFailed,
)

from utils.helpers import clean_text, seconds_to_timestamp


@dataclass
class TranscriptResult:
    """A clean transcript response that the app can render easily."""

    segments: list[dict]
    full_text: str
    timestamped_text: str
    language_code: str


LANGUAGE_PRIORITY = {
    "English": ["en", "en-US", "en-GB"],
    "Tamil": ["ta", "en", "en-US", "en-GB"],
    "Hindi": ["hi", "en", "en-US", "en-GB"],
}


def _segment_value(segment: object, key: str, default: object = "") -> object:
    """Read segment values from both dict-style and object-style transcript APIs."""

    if isinstance(segment, dict):
        return segment.get(key, default)
    return getattr(segment, key, default)


def _normalize_segments(raw_segments: object) -> list[dict]:
    """Convert transcript snippets into plain dictionaries used by the app."""

    normalized_segments = []
    for segment in raw_segments:
        normalized_segments.append(
            {
                "text": str(_segment_value(segment, "text", "")),
                "start": float(_segment_value(segment, "start", 0) or 0),
                "duration": float(_segment_value(segment, "duration", 0) or 0),
            }
        )
    return normalized_segments


def _fetch_with_new_api(video_id: str, languages: list[str]) -> tuple[list[dict], str]:
    """Fetch transcript using youtube-transcript-api 1.x."""

    api = YouTubeTranscriptApi()
    transcript = api.fetch(video_id, languages=languages)
    segments = _normalize_segments(transcript)
    language_code = getattr(transcript, "language_code", languages[0])
    return segments, language_code


def _fetch_with_old_api(video_id: str, languages: list[str]) -> tuple[list[dict], str]:
    """Fetch transcript using youtube-transcript-api 0.x."""

    transcript_list = YouTubeTranscriptApi.list_transcripts(video_id)

    try:
        transcript = transcript_list.find_transcript(languages)
    except NoTranscriptFound:
        transcript = transcript_list.find_generated_transcript(languages)

    segments = _normalize_segments(transcript.fetch())
    return segments, transcript.language_code


def fetch_transcript(video_id: str, output_language: str = "English") -> TranscriptResult:
    """Fetch a transcript and return full text plus timestamped segments."""

    preferred_languages = LANGUAGE_PRIORITY.get(output_language, ["en"])

    try:
        if hasattr(YouTubeTranscriptApi, "list_transcripts"):
            segments, language_code = _fetch_with_old_api(video_id, preferred_languages)
        else:
            segments, language_code = _fetch_with_new_api(video_id, preferred_languages)

    except (IpBlocked, RequestBlocked, YouTubeRequestFailed) as exc:
        raise RuntimeError(
            "YouTube is temporarily rate-limiting transcript requests. Wait 10-30 minutes, try another video, "
            "or run the app from a different network. This is a YouTube transcript endpoint limit, not a Gemini error."
        ) from exc
    except (TranscriptsDisabled, NoTranscriptFound) as exc:
        raise ValueError(
            "Transcript is not available for this video. Try another video or one with captions enabled."
        ) from exc
    except Exception as exc:
        error_text = str(exc).lower()
        if "no element found" in error_text or "line 1, column 0" in error_text:
            raise RuntimeError(
                "YouTube returned an empty transcript response. This usually happens because YouTube is blocking "
                "or rate-limiting transcript requests from your network. Try again later, switch networks, or use "
                "Manual Transcript Mode in the app."
            ) from exc
        raise RuntimeError(f"Could not fetch transcript: {exc}") from exc

    full_text = clean_text(" ".join(segment["text"] for segment in segments))

    timestamped_lines = [
        f"[{seconds_to_timestamp(segment['start'])}] {clean_text(segment['text'])}"
        for segment in segments
        if clean_text(segment["text"])
    ]

    return TranscriptResult(
        segments=segments,
        full_text=full_text,
        timestamped_text="\n".join(timestamped_lines),
        language_code=language_code,
    )
