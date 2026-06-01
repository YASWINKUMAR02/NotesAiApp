"""PDF export utilities for generated notes."""

from __future__ import annotations

import re
import tempfile
import textwrap
from pathlib import Path

from fpdf import FPDF


PROJECT_ROOT = Path(__file__).resolve().parents[1]


def _find_unicode_font() -> Path | None:
    """Find a Unicode font for English, Tamil, and Hindi PDF output."""

    candidate_paths = [
        PROJECT_ROOT / "assets" / "NotoSans-Regular.ttf",
        PROJECT_ROOT / "assets" / "NotoSansTamil-Regular.ttf",
        Path("C:/Windows/Fonts/Nirmala.ttf"),
        Path("C:/Windows/Fonts/Arial.ttf"),
    ]
    return next((path for path in candidate_paths if path.exists()), None)


def _strip_markdown(text: str) -> str:
    """Convert Markdown-ish output into readable plain text for PDF export."""

    text = re.sub(r"```.*?```", "", text, flags=re.DOTALL)
    text = re.sub(r"^#{1,6}\s*", "", text, flags=re.MULTILINE)
    text = re.sub(r"\*\*(.*?)\*\*", r"\1", text)
    text = re.sub(r"\[(.*?)\]\((.*?)\)", r"\1", text)
    return text.strip()


def _wrap_long_words(text: str, max_word_length: int = 42) -> str:
    """Insert breaks into very long tokens so FPDF can wrap them safely."""

    def wrap_match(match: re.Match[str]) -> str:
        return " ".join(textwrap.wrap(match.group(0), max_word_length))

    return re.sub(r"\S{" + str(max_word_length + 1) + r",}", wrap_match, text)


def _wrap_paragraph(text: str, width: int = 92) -> list[str]:
    """Wrap one paragraph into short lines before sending it to FPDF."""

    text = _safe_pdf_text(text)
    if not text:
        return [""]

    return textwrap.wrap(
        text,
        width=width,
        break_long_words=True,
        break_on_hyphens=True,
        replace_whitespace=False,
    )


def _safe_pdf_text(text: str) -> str:
    """Normalize text for reliable PDF rendering."""

    replacements = {
        "\u2013": "-",
        "\u2014": "-",
        "\u2018": "'",
        "\u2019": "'",
        "\u201c": '"',
        "\u201d": '"',
        "\u2022": "-",
    }
    for old, new in replacements.items():
        text = text.replace(old, new)
    return _wrap_long_words(text)


def _write_wrapped_text(pdf: FPDF, text: str, line_height: float = 5.5, width: int = 92) -> None:
    """Write text safely by wrapping each paragraph into short PDF lines."""

    for paragraph in text.splitlines():
        if not paragraph.strip():
            pdf.ln(line_height / 2)
            continue

        for line in _wrap_paragraph(paragraph, width=width):
            pdf.cell(0, line_height, line, new_x="LMARGIN", new_y="NEXT")


class NotesPDF(FPDF):
    """Simple branded PDF layout for notes."""

    def header(self) -> None:
        self.set_font(self.font_family, "B", 12)
        self.set_text_color(39, 54, 70)
        self.cell(0, 8, "YouTube Notes AI", border=0, ln=1, align="R")
        self.ln(2)

    def footer(self) -> None:
        self.set_y(-15)
        self.set_font(self.font_family, "", 9)
        self.set_text_color(120, 120, 120)
        self.cell(0, 10, f"Page {self.page_no()}", align="C")


def create_pdf_bytes(
    video_title: str,
    notes_markdown: str,
    keywords: list[str],
    reading_time: int,
) -> bytes:
    """Create a downloadable PDF as bytes."""

    font_path = _find_unicode_font()
    pdf = NotesPDF()
    pdf.set_auto_page_break(auto=True, margin=16)

    if font_path:
        pdf.add_font("PortfolioFont", "", str(font_path))
        pdf.add_font("PortfolioFont", "B", str(font_path))
        pdf.font_family = "PortfolioFont"
    else:
        pdf.font_family = "Helvetica"

    pdf.add_page()
    pdf.set_text_color(20, 24, 32)
    pdf.set_font(pdf.font_family, "B", 16)
    _write_wrapped_text(pdf, video_title, line_height=7, width=70)
    pdf.ln(3)

    pdf.set_font(pdf.font_family, "", 9)
    pdf.set_text_color(80, 87, 98)
    _write_wrapped_text(pdf, f"Estimated reading time: {reading_time} minute(s)", line_height=5, width=95)
    _write_wrapped_text(
        pdf,
        "Keywords: " + (", ".join(keywords) if keywords else "Not available"),
        line_height=5,
        width=95,
    )
    pdf.ln(4)

    pdf.set_text_color(35, 38, 47)
    pdf.set_font(pdf.font_family, "", 9)
    plain_notes = _strip_markdown(notes_markdown)
    _write_wrapped_text(pdf, plain_notes, line_height=5.3, width=92)

    with tempfile.NamedTemporaryFile(delete=False, suffix=".pdf") as tmp_file:
        temp_path = Path(tmp_file.name)

    try:
        pdf.output(str(temp_path))
        return temp_path.read_bytes()
    finally:
        temp_path.unlink(missing_ok=True)
