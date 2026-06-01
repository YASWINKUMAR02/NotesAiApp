"""Gemini-powered note generation utilities."""

from __future__ import annotations

import os
from dataclasses import dataclass

import google.generativeai as genai
from dotenv import load_dotenv


load_dotenv()


@dataclass
class SummaryConfig:
    """User-controlled AI generation settings."""

    language: str = "English"
    note_depth: str = "Detailed"
    quiz_count: int = 8
    interview_count: int = 8


def _language_instruction(language: str) -> str:
    """Return a clear language instruction for the Gemini prompt."""

    if language == "Tamil":
        return "Write the complete answer in Tamil. Keep technical terms in English where they are commonly used."
    if language == "Hindi":
        return "Write the complete answer in Hindi. Keep common technical terms in English where helpful."
    return "Write the complete answer in clear, professional English."


def build_notes_prompt(
    transcript_text: str,
    timestamped_text: str,
    video_title: str,
    config: SummaryConfig,
) -> str:
    """Create an optimized educational prompt for Gemini."""

    return f"""
You are an expert AI study-notes assistant for final-year AIML students.

Task:
Generate structured, educational notes from the YouTube transcript below.

Language:
{_language_instruction(config.language)}

Style:
- Use clean Markdown.
- Be accurate and do not invent facts outside the transcript.
- Explain technical concepts in a beginner-friendly way.
- Prefer concise bullets, but include enough depth for exam and interview preparation.
- Use the exact section headings listed below.

Video Title:
{video_title}

Required Sections:
## Executive Summary
Write a compact overview of the video.

## Key Concepts
List the main concepts with short explanations.

## Important Definitions
Define important terms mentioned or implied in the transcript.

## Detailed Notes
Create structured notes with headings and bullet points. Note depth: {config.note_depth}.

## Timestamped Notes
Create important timestamped notes using the timestamped transcript. Format each item exactly like:
[02:15] Topic or insight

## Action Items
List practical steps a learner can take after watching.

## Interview Questions
Create {config.interview_count} interview questions with strong sample answers.

## Quiz Questions with Answers
Create {config.quiz_count} quiz questions. Include the correct answer after each question.

## Technical Explanation
Explain any technical workflow, algorithm, framework, or architecture discussed.

Transcript:
{transcript_text[:28000]}

Timestamped Transcript:
{timestamped_text[:12000]}
""".strip()


def _get_setting(name: str, default: str | None = None) -> str | None:
    """Read a setting from environment variables or Streamlit Cloud secrets."""

    value = os.getenv(name)
    if value:
        return value

    try:
        import streamlit as st

        return st.secrets.get(name, default)
    except Exception:
        return default


def generate_notes(
    transcript_text: str,
    timestamped_text: str,
    video_title: str,
    config: SummaryConfig,
) -> str:
    """Generate notes with the Gemini API and return Markdown text."""

    api_key = _get_setting("GEMINI_API_KEY")
    if not api_key or api_key == "your_gemini_api_key_here":
        raise ValueError("Missing Gemini API key. Add GEMINI_API_KEY to your .env file or Streamlit secrets.")

    genai.configure(api_key=api_key)
    model_name = _get_setting("GEMINI_MODEL", "gemini-2.5-flash")
    model = genai.GenerativeModel(model_name)
    prompt = build_notes_prompt(transcript_text, timestamped_text, video_title, config)

    try:
        response = model.generate_content(
            prompt,
            generation_config={
                "temperature": 0.35,
                "top_p": 0.9,
                "max_output_tokens": 8192,
            },
        )
    except Exception as exc:
        raise RuntimeError(f"Gemini API error: {exc}") from exc

    if not getattr(response, "text", None):
        raise RuntimeError("Gemini returned an empty response. Try again with a shorter transcript or lower note depth.")

    return response.text.strip()
