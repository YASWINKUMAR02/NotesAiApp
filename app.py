"""Streamlit entry point for YouTube Notes AI."""

from __future__ import annotations

import html
import json
import time

import streamlit as st
import streamlit.components.v1 as components

from utils.helpers import (
    build_topic_list,
    count_words,
    estimate_reading_time,
    extract_keywords,
    extract_video_id,
    fetch_video_metadata,
    fetch_video_title,
    get_thumbnail_url,
    load_history,
    save_history_entry,
)
from utils.pdf_generator import create_pdf_bytes
from utils.summarizer import SummaryConfig, generate_notes
from utils.transcript import TranscriptResult, fetch_transcript


st.set_page_config(
    page_title="YouTube Notes AI",
    page_icon="YT",
    layout="wide",
    initial_sidebar_state="collapsed",
)


CUSTOM_CSS = """
<style>
    :root {
        --ink: #1F2937;
        --muted: #667085;
        --paper: #FFFFFF;
        --wash: #F7F4ED;
        --line: #E7E0D4;
        --accent: #2F6FED;
        --accent-soft: #EAF1FF;
        --green: #0F9F7A;
    }
    .stApp {
        background:
            linear-gradient(180deg, rgba(255, 255, 255, 0.72), rgba(247, 244, 237, 0.96)),
            var(--wash);
        color: var(--ink);
    }
    .main .block-container {
        padding-top: 1.4rem;
        padding-bottom: 3rem;
        max-width: 1120px;
    }
    [data-testid="stSidebar"] {
        display: none;
    }
    [data-testid="collapsedControl"] {
        display: none;
    }
    .topbar {
        display: flex;
        align-items: flex-start;
        justify-content: space-between;
        gap: 1rem;
        margin-bottom: 1rem;
    }
    .app-title {
        font-size: clamp(2.1rem, 5vw, 3.7rem);
        font-weight: 850;
        line-height: 1;
        margin-bottom: 0.55rem;
        letter-spacing: 0;
        color: #111827;
    }
    .subtitle {
        color: var(--muted);
        font-size: 1.05rem;
        max-width: 790px;
        line-height: 1.65;
    }
    .hero-panel {
        padding: 1.65rem 1.7rem;
        border: 1px solid var(--line);
        border-radius: 8px;
        background: rgba(255, 255, 255, 0.82);
        box-shadow: 0 18px 45px rgba(31, 41, 55, 0.07);
        margin-bottom: 1.2rem;
    }
    .hero-panel.compact {
        flex: 1;
        margin-bottom: 0;
    }
    .reader-note {
        margin-top: 0.8rem;
        color: var(--muted);
        font-size: 0.95rem;
        line-height: 1.55;
    }
    .metric-card {
        border: 1px solid var(--line);
        border-radius: 8px;
        padding: 1rem;
        background: var(--paper);
        box-shadow: 0 10px 25px rgba(31, 41, 55, 0.06);
    }
    [data-testid="stMetric"] {
        background: #FFFFFF;
        border: 1px solid var(--line);
        border-radius: 8px;
        padding: 0.9rem 1rem;
        box-shadow: 0 8px 22px rgba(31, 41, 55, 0.05);
    }
    [data-testid="stMetricLabel"] {
        color: var(--muted);
    }
    [data-testid="stMetricValue"] {
        color: #111827;
        font-weight: 750;
    }
    div[data-testid="stTabs"] button {
        color: var(--muted);
        font-weight: 650;
    }
    div[data-testid="stTabs"] button[aria-selected="true"] {
        color: var(--accent);
    }
    .stTextInput input,
    .stTextArea textarea {
        background: #FFFFFF;
        color: var(--ink);
        border: 1px solid #D8D2C8;
        border-radius: 8px;
    }
    .stButton button,
    .stDownloadButton button {
        border-radius: 8px;
        min-height: 2.85rem;
        font-weight: 750;
    }
    .stButton button[kind="primary"] {
        background: var(--accent);
        border-color: var(--accent);
        color: #FFFFFF;
    }
    .stButton button[kind="primary"] p {
        color: #FFFFFF;
        font-weight: 750;
    }
    .keyword-chip {
        display: inline-block;
        padding: 0.35rem 0.68rem;
        border: 1px solid #BFD4FF;
        border-radius: 999px;
        margin: 0.2rem;
        color: #1D4ED8;
        background: var(--accent-soft);
        font-size: 0.88rem;
        font-weight: 650;
    }
    .copy-box textarea {
        font-family: ui-monospace, SFMono-Regular, Menlo, Consolas, monospace;
    }
    div[data-testid="stExpander"] {
        border: 1px solid var(--line);
        border-radius: 8px;
        background: #FFFFFF;
        box-shadow: 0 8px 24px rgba(31, 41, 55, 0.045);
        margin-bottom: 0.75rem;
    }
    div[data-testid="stExpander"] summary {
        color: #111827;
        font-weight: 780;
        font-size: 1rem;
    }
    div[data-testid="stExpander"] p,
    div[data-testid="stExpander"] li {
        color: #2F3A4A;
        line-height: 1.72;
        font-size: 1rem;
    }
    div[data-testid="stExpander"] h1,
    div[data-testid="stExpander"] h2,
    div[data-testid="stExpander"] h3 {
        color: #111827;
        letter-spacing: 0;
    }
    .section-title {
        margin-top: 1.1rem;
        margin-bottom: 0.35rem;
        color: #111827;
        font-size: 1.25rem;
        font-weight: 800;
    }
    .reading-shell {
        border-left: 4px solid var(--accent);
        padding: 0.8rem 1rem;
        background: #FFFFFF;
        border-radius: 8px;
        margin: 1rem 0;
        color: var(--muted);
        line-height: 1.6;
    }
    .preview-card {
        display: grid;
        grid-template-columns: 168px 1fr;
        gap: 1rem;
        align-items: center;
        border: 1px solid var(--line);
        border-radius: 8px;
        background: #FFFFFF;
        padding: 0.75rem;
        box-shadow: 0 10px 24px rgba(31, 41, 55, 0.06);
        margin: 0.7rem 0 1rem;
    }
    .preview-card img {
        width: 168px;
        aspect-ratio: 16 / 9;
        object-fit: cover;
        border-radius: 6px;
        border: 1px solid #E5E7EB;
    }
    .preview-title {
        color: #111827;
        font-weight: 800;
        line-height: 1.35;
        margin-bottom: 0.35rem;
    }
    .preview-meta {
        color: var(--muted);
        font-size: 0.92rem;
    }
    .badge {
        display: inline-block;
        padding: 0.22rem 0.55rem;
        border-radius: 999px;
        background: var(--accent-soft);
        color: #1D4ED8;
        font-size: 0.78rem;
        font-weight: 750;
        margin-top: 0.45rem;
    }
    .history-card {
        border: 1px solid var(--line);
        border-radius: 8px;
        background: #FFFFFF;
        overflow: hidden;
        box-shadow: 0 10px 26px rgba(31, 41, 55, 0.06);
        margin-bottom: 1rem;
    }
    .history-card img {
        width: 100%;
        aspect-ratio: 16 / 9;
        object-fit: cover;
        display: block;
    }
    .history-body {
        padding: 0.85rem;
    }
    .history-title {
        color: #111827;
        font-weight: 800;
        line-height: 1.35;
        margin-bottom: 0.4rem;
    }
    .history-date {
        color: var(--muted);
        font-size: 0.85rem;
        margin-top: 0.35rem;
    }
    div[data-testid="stSegmentedControl"] {
        background: #FFFFFF;
        border: 1px solid var(--line);
        border-radius: 999px;
        padding: 0.25rem;
        box-shadow: 0 8px 20px rgba(31, 41, 55, 0.05);
    }
    div[data-testid="stSegmentedControl"] label {
        border-radius: 999px;
        font-weight: 750;
    }
    @media (max-width: 760px) {
        .hero-panel {
            padding: 1.15rem;
        }
        .topbar {
            display: block;
        }
        .preview-card {
            grid-template-columns: 1fr;
        }
        .preview-card img {
            width: 100%;
        }
        .main .block-container {
            padding-left: 1rem;
            padding-right: 1rem;
        }
    }
</style>
"""


def render_copy_button(text: str) -> None:
    """Render a small browser-side copy button for generated notes."""

    notes_json = json.dumps(text)
    components.html(
        f"""
        <button id="copy-notes" style="
            border: 0;
            border-radius: 8px;
            padding: 0.55rem 0.8rem;
            color: #FFFFFF;
            background: #2F6FED;
            cursor: pointer;
            font-weight: 700;
        ">Copy Notes</button>
        <span id="copy-status" style="margin-left: 10px; color: #667085;"></span>
        <script>
            const button = document.getElementById("copy-notes");
            const status = document.getElementById("copy-status");
            const notes = {notes_json};
            button.onclick = async () => {{
                await navigator.clipboard.writeText(notes);
                status.innerText = "Copied";
                setTimeout(() => status.innerText = "", 1600);
            }};
        </script>
        """,
        height=48,
    )


def split_notes_sections(notes_markdown: str) -> dict[str, str]:
    """Split Gemini's Markdown notes into expandable Streamlit sections."""

    sections: dict[str, str] = {}
    current_heading = "Generated Notes"
    buffer: list[str] = []

    for line in notes_markdown.splitlines():
        if line.startswith("## "):
            sections[current_heading] = "\n".join(buffer).strip()
            current_heading = line.replace("## ", "").strip()
            buffer = []
        else:
            buffer.append(line)

    sections[current_heading] = "\n".join(buffer).strip()
    return {heading: body for heading, body in sections.items() if body}


def build_manual_transcript(text: str) -> TranscriptResult:
    """Create a transcript object from user-pasted transcript text."""

    clean_lines = [line.strip() for line in text.splitlines() if line.strip()]
    full_text = "\n".join(clean_lines)
    timestamped_text = "\n".join(f"[00:00] {line}" for line in clean_lines[:250])
    return TranscriptResult(
        segments=[],
        full_text=full_text,
        timestamped_text=timestamped_text,
        language_code="manual",
    )


@st.cache_data(show_spinner=False, ttl=3600)
def get_cached_video_metadata(video_id: str) -> dict[str, str]:
    """Cache preview metadata to avoid repeated calls while typing."""

    return fetch_video_metadata(video_id)


def render_video_preview(video_id: str) -> dict[str, str]:
    """Render a compact live YouTube preview card."""

    metadata = get_cached_video_metadata(video_id)
    st.markdown(
        f"""
        <div class="preview-card">
            <img src="{html.escape(metadata['thumbnail_url'])}" alt="Video thumbnail">
            <div>
                <div class="preview-title">{html.escape(metadata['title'])}</div>
                <div class="preview-meta">Video ID: {html.escape(video_id)} | {html.escape(metadata['duration'])}</div>
                <span class="badge">Preview detected</span>
            </div>
        </div>
        """,
        unsafe_allow_html=True,
    )
    return metadata


def find_section(sections: dict[str, str], keywords: tuple[str, ...]) -> str:
    """Find the first generated section whose heading contains any keyword."""

    for heading, content in sections.items():
        normalized_heading = heading.lower()
        if any(keyword in normalized_heading for keyword in keywords):
            return content
    return "This section was not generated separately by Gemini for this transcript."


def render_generated_sections(notes_markdown: str) -> None:
    """Render the main study sections as icon tabs."""

    sections = split_notes_sections(notes_markdown)
    section_tabs = st.tabs(
        [
            "📌 Summary",
            "💡 Key Concepts",
            "⏱ Timestamped Notes",
            "❓ Quiz Questions",
            "🎤 Interview Questions",
        ]
    )
    section_map = [
        (section_tabs[0], ("summary", "executive"), "Summary"),
        (section_tabs[1], ("key concepts", "concepts"), "Key Concepts"),
        (section_tabs[2], ("timestamped", "timestamps"), "Timestamped Notes"),
        (section_tabs[3], ("quiz",), "Quiz Questions"),
        (section_tabs[4], ("interview",), "Interview Questions"),
    ]

    for tab, keywords, title in section_map:
        with tab:
            st.markdown(find_section(sections, keywords))

    shown_headings = {
        "Executive Summary",
        "Key Concepts",
        "Timestamped Notes",
        "Quiz Questions with Answers",
        "Interview Questions",
    }
    extra_sections = {
        heading: content
        for heading, content in sections.items()
        if heading not in shown_headings and content
    }
    if extra_sections:
        with st.expander("More Generated Notes"):
            for heading, content in extra_sections.items():
                st.markdown(f"### {heading}")
                st.markdown(content)


def render_history() -> None:
    """Render previously generated summaries as a searchable card grid."""

    history = load_history()
    if not history:
        st.info("No history yet. Generate notes to see recent work here.")
        return

    search_query = st.text_input("Search saved notes", placeholder="Search by title, keyword, or language...")
    if search_query:
        query = search_query.lower()
        history = [
            item for item in history
            if query in item.get("video_title", "").lower()
            or query in item.get("language", "").lower()
            or query in " ".join(item.get("keywords", [])).lower()
        ]

    if not history:
        st.info("No saved notes match your search.")
        return

    for index in range(0, len(history), 2):
        columns = st.columns(2)
        for column, item in zip(columns, history[index:index + 2]):
            video_id = extract_video_id(item.get("video_url", ""))
            thumbnail_url = item.get("thumbnail_url") or (get_thumbnail_url(video_id) if video_id else "")
            with column:
                st.markdown(
                    f"""
                    <div class="history-card">
                        {'<img src="' + html.escape(thumbnail_url) + '" alt="Video thumbnail">' if thumbnail_url else ''}
                        <div class="history-body">
                            <div class="history-title">{html.escape(item.get('video_title', 'YouTube Video'))}</div>
                            <span class="badge">{html.escape(item.get('note_depth', 'Detailed'))}</span>
                            <div class="history-date">Saved: {html.escape(item.get('created_at', 'Unknown date'))}</div>
                        </div>
                    </div>
                    """,
                    unsafe_allow_html=True,
                )


def main() -> None:
    """Run the Streamlit application."""

    st.markdown(CUSTOM_CSS, unsafe_allow_html=True)

    if "history_count" not in st.session_state:
        st.session_state.history_count = len(load_history())
    if "last_preview" not in st.session_state:
        st.session_state.last_preview = {}

    top_left, top_right = st.columns([10, 1.4])
    with top_left:
        st.markdown(
            """
            <div class="hero-panel compact">
                <div class="app-title">YouTube Notes AI</div>
                <div class="subtitle">
                    A calm study workspace that turns YouTube videos into readable notes, timestamped summaries,
                    interview prep, quizzes, keywords, and downloadable PDFs.
                </div>
                <div class="reader-note">
                    Paste a video link when transcripts are available, or switch on Manual Transcript Mode for a reliable demo.
                </div>
            </div>
            """,
            unsafe_allow_html=True,
        )
    with top_right:
        with st.popover("⚙ Settings", use_container_width=True):
            st.subheader("Generation Settings")
            language = st.segmented_control(
                "Output language",
                ["English", "Tamil", "Hindi"],
                default="English",
            )
            note_depth = st.segmented_control(
                "Note depth",
                ["Concise", "Detailed", "Exam-focused"],
                default="Detailed",
            )
            quiz_count = st.slider("Quiz questions", min_value=3, max_value=15, value=8)
            interview_count = st.slider("Interview questions", min_value=3, max_value=15, value=8)
            st.caption("Add your Gemini API key in `.env` before running the app.")

    st.write("")

    history_badge = f" ({st.session_state.history_count})" if st.session_state.history_count else ""
    active_page = st.segmented_control(
        "Navigation",
        ["📝 Generate Notes", f"🕘 Saved History{history_badge}"],
        default="📝 Generate Notes",
        label_visibility="collapsed",
    )

    if active_page == "📝 Generate Notes":
        video_url = st.text_input("YouTube video URL", placeholder="https://www.youtube.com/watch?v=...")
        video_id = extract_video_id(video_url)
        preview_metadata = {}
        if video_id:
            preview_metadata = render_video_preview(video_id)
            st.session_state.last_preview = preview_metadata

        manual_mode = st.checkbox("Manual Transcript Mode")
        manual_transcript = ""
        if manual_mode:
            manual_transcript = st.text_area(
                "Paste transcript text",
                height=220,
                placeholder="Paste transcript here when YouTube blocks automatic transcript fetching.",
            )
        generate_clicked = st.button("Generate AI Notes", type="primary", use_container_width=True)

        if generate_clicked:
            start_time = time.perf_counter()
            video_id = extract_video_id(video_url)

            if not video_id:
                st.error("Invalid YouTube URL. Paste a valid YouTube video, Shorts, Live, Embed URL, or 11-character video ID.")
                st.stop()

            try:
                metadata = preview_metadata or get_cached_video_metadata(video_id)
                video_title = metadata.get("title") or fetch_video_title(video_id)

                with st.status("Preparing AI notes...", expanded=True) as status:
                    st.write("Fetching transcript")
                    if manual_mode:
                        if count_words(manual_transcript) < 20:
                            st.error("Manual transcript is too short. Paste at least a few sentences before generating notes.")
                            st.stop()
                        transcript = build_manual_transcript(manual_transcript)
                    else:
                        transcript = fetch_transcript(video_id, language)

                    st.write("Analysing content")
                    word_count = count_words(transcript.full_text)
                    transcript_length = len(transcript.full_text)
                    keywords = extract_keywords(transcript.full_text)
                    topics = build_topic_list(keywords)

                    config = SummaryConfig(
                        language=language,
                        note_depth=note_depth,
                        quiz_count=quiz_count,
                        interview_count=interview_count,
                    )

                    st.write("Generating notes")
                    notes_markdown = generate_notes(
                        transcript.full_text,
                        transcript.timestamped_text,
                        video_title,
                        config,
                    )
                    st.write("Building quiz and interview questions")
                    status.update(label="Notes ready.", state="complete", expanded=False)

                processing_time = round(time.perf_counter() - start_time, 2)
                reading_time = estimate_reading_time(notes_markdown)
                summary_length = len(notes_markdown)

                save_history_entry(
                    {
                        "video_title": video_title,
                        "video_url": video_url,
                        "language": language,
                        "note_depth": note_depth,
                        "word_count": word_count,
                        "reading_time": reading_time,
                        "keywords": keywords,
                        "thumbnail_url": metadata.get("thumbnail_url") or get_thumbnail_url(video_id),
                    }
                )
                st.session_state.history_count = len(load_history())

                st.success("AI notes generated successfully.")
                st.subheader(video_title)

                metric_cols = st.columns(4)
                metric_cols[0].metric("Transcript Length", f"{transcript_length:,} chars")
                metric_cols[1].metric("Number of Words", f"{word_count:,}")
                metric_cols[2].metric("Summary Length", f"{summary_length:,} chars")
                metric_cols[3].metric("Processing Time", f"{processing_time}s")

                st.markdown('<div class="section-title">Reading Overview</div>', unsafe_allow_html=True)
                st.write("**Extracted Topics**")
                st.write(", ".join(topics) if topics else "No topics found.")

                st.write("**Keywords**")
                st.markdown("".join(f'<span class="keyword-chip">{html.escape(keyword)}</span>' for keyword in keywords), unsafe_allow_html=True)

                st.divider()
                st.markdown(
                    '<div class="reading-shell">Your notes are organized like a study reader. Open each section as needed, then export or copy the final notes.</div>',
                    unsafe_allow_html=True,
                )
                render_generated_sections(notes_markdown)

                col_download, col_copy = st.columns([1, 1])
                with col_download:
                    try:
                        pdf_bytes = create_pdf_bytes(video_title, notes_markdown, keywords, reading_time)
                        st.download_button(
                            "Download PDF",
                            data=pdf_bytes,
                            file_name=f"{video_id}_youtube_notes_ai.pdf",
                            mime="application/pdf",
                            use_container_width=True,
                        )
                    except Exception as exc:
                        st.warning(f"Notes were generated, but PDF export failed: {exc}")
                with col_copy:
                    render_copy_button(notes_markdown)

                with st.expander("Raw Transcript"):
                    st.text_area("Transcript", transcript.full_text, height=220)

            except ValueError as exc:
                st.error(str(exc))
            except RuntimeError as exc:
                st.error(str(exc))
            except Exception as exc:
                st.error(f"Unexpected error: {exc}")

    else:
        render_history()


if __name__ == "__main__":
    main()
