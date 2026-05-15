"""LinkedIn PDF extraction via PyMuPDF.

Returns a best-effort profile dict. Gemini downstream does the actual sense-making,
so we just need to surface ALL the text plus a few heuristic fields it can lean on.
"""
from __future__ import annotations

import logging
import re
from typing import Any

import fitz

logger = logging.getLogger(__name__)

_SECTION_HEADERS = [
    "summary",
    "about",
    "experience",
    "education",
    "skills",
    "licenses",
    "certifications",
    "languages",
    "projects",
    "publications",
    "honors",
    "awards",
    "volunteer",
    "interests",
    "contact",
    "top skills",
]

_HEADER_RE = re.compile(
    r"^\s*(" + "|".join(re.escape(h) for h in _SECTION_HEADERS) + r")\s*$",
    re.IGNORECASE,
)


def _extract_text(pdf_bytes: bytes) -> str:
    chunks: list[str] = []
    try:
        doc_cm = fitz.open(stream=pdf_bytes, filetype="pdf")
    except Exception as exc:
        raise ValueError(f"PyMuPDF could not open the file as a PDF: {exc}") from exc
    with doc_cm as doc:
        for page in doc:
            chunks.append(page.get_text("text"))
    return "\n".join(chunks)


def _split_sections(text: str) -> dict[str, str]:
    sections: dict[str, list[str]] = {"_preamble": []}
    current = "_preamble"

    for raw_line in text.splitlines():
        line = raw_line.strip()
        if not line:
            sections.setdefault(current, []).append("")
            continue

        match = _HEADER_RE.match(line)
        if match:
            current = match.group(1).lower()
            sections.setdefault(current, [])
            continue

        sections.setdefault(current, []).append(line)

    return {k: "\n".join(v).strip() for k, v in sections.items()}


_NAME_RE = re.compile(
    r"^[A-Z][a-zA-Z'\-\.]+(?:\s+[A-Z][a-zA-Z'\-\.]+){1,3}$"
)
_SKIP_RE = re.compile(
    r"http|www\.|@|linkedin\.com|\d|page\s+\d|\.pdf",
    re.IGNORECASE,
)
_LOCATION_RE = re.compile(r".+,.+")  # "City, Region" pattern
# Only match Summary/About as the anchor — not sidebar headers like Contact/Skills.
_SUMMARY_ANCHOR_RE = re.compile(r"^\s*(summary|about)\s*$", re.IGNORECASE)


def _find_name_and_headline(full_text: str) -> tuple[str, str]:
    """Locate name + headline by scanning the lines immediately before Summary/About.

    LinkedIn PDFs often put sidebar content (Contact, Top Skills, etc.) first in
    the text stream, so the person's name does not appear in the preamble. Instead
    it sits just before the 'Summary' section header.
    """
    lines = full_text.splitlines()

    # Find the index of the first Summary / About section header (not other headers)
    summary_idx: int | None = None
    for i, raw in enumerate(lines):
        stripped = raw.strip()
        if _SUMMARY_ANCHOR_RE.match(stripped):
            summary_idx = i
            break

    if summary_idx is None or summary_idx == 0:
        return "Unknown", ""

    # Collect the 8 non-empty lines immediately before the Summary header.
    # LinkedIn PDF layout for the personal info block is:
    #   [Name]
    #   [Headline]
    #   [Location]
    #   Summary
    # We iterate from FARTHEST (deepest in the block) to CLOSEST (just before Summary)
    # so the name is encountered before the location.
    candidates: list[tuple[int, str]] = []
    for i in range(summary_idx - 1, max(-1, summary_idx - 9), -1):
        stripped = lines[i].strip()
        if stripped:
            candidates.append((i, stripped))
    # Reverse so we scan from farthest → closest (name precedes headline/location)
    candidates = list(reversed(candidates))

    # Find the first candidate that looks like a proper person name (short, Title Case)
    name = "Unknown"
    name_line_idx: int | None = None
    for idx, text in candidates:
        if _SKIP_RE.search(text):
            continue
        if len(text) > 40:
            continue
        if _NAME_RE.match(text):
            name = text
            name_line_idx = idx
            break

    if name == "Unknown":
        return "Unknown", ""

    # Headline: the line immediately after the name in the original text
    headline = ""
    if name_line_idx is not None:
        for i in range(name_line_idx + 1, min(len(lines), name_line_idx + 4)):
            stripped = lines[i].strip()
            if not stripped:
                continue
            if _SKIP_RE.search(stripped):
                break
            # Skip if it looks like a plain location ("City, Region" or just "City Country")
            if _LOCATION_RE.match(stripped):
                break
            # Skip if it's another section header
            if _HEADER_RE.match(stripped):
                break
            headline = stripped
            break

    return name, headline


def _guess_name_and_headline(preamble: str) -> tuple[str, str]:
    lines = [ln.strip() for ln in preamble.splitlines() if ln.strip()]
    name = lines[0] if lines else "Unknown"
    headline = lines[1] if len(lines) > 1 else ""
    return name, headline


def _parse_skills(section_text: str) -> list[str]:
    if not section_text:
        return []
    candidates: list[str] = []
    for line in section_text.splitlines():
        line = line.strip(" \t-•*")
        if not line:
            continue
        for piece in re.split(r"[,;]|\s•\s", line):
            piece = piece.strip()
            if piece and len(piece) <= 60:
                candidates.append(piece)
    seen: set[str] = set()
    unique: list[str] = []
    for skill in candidates:
        key = skill.lower()
        if key in seen:
            continue
        seen.add(key)
        unique.append(skill)
    return unique[:40]


def _parse_experience_blocks(section_text: str) -> list[dict[str, str]]:
    if not section_text:
        return []
    lines = [ln.strip() for ln in section_text.splitlines() if ln.strip()]
    blocks: list[dict[str, str]] = []
    buffer: list[str] = []

    def flush() -> None:
        if not buffer:
            return
        title = buffer[0]
        company = buffer[1] if len(buffer) > 1 else ""
        dates = next(
            (b for b in buffer[2:] if re.search(r"\d{4}", b) or "present" in b.lower()),
            "",
        )
        description_lines = [b for b in buffer if b not in {title, company, dates}]
        blocks.append(
            {
                "title": title,
                "company": company,
                "dates": dates,
                "description": " ".join(description_lines)[:600],
            }
        )

    for line in lines:
        if re.match(r"^(\d{4}|Jan|Feb|Mar|Apr|May|Jun|Jul|Aug|Sep|Oct|Nov|Dec)", line) and buffer:
            buffer.append(line)
            continue
        if line.endswith(":") or (len(buffer) >= 4 and line and line[0].isupper()):
            flush()
            buffer = [line.rstrip(":")]
            continue
        buffer.append(line)

    flush()
    return blocks[:15]


def parse_linkedin_pdf(pdf_bytes: bytes) -> dict[str, Any]:
    """Extract a profile dict from a LinkedIn-style PDF.

    Raises ValueError if the PDF has no extractable text.
    """
    text = _extract_text(pdf_bytes).strip()
    if not text:
        raise ValueError("PDF contained no extractable text")

    sections = _split_sections(text)
    preamble = sections.get("_preamble", "")

    # Try the more reliable pre-Summary heuristic first; fall back to preamble.
    name, headline = _find_name_and_headline(text)
    if name == "Unknown":
        name, headline = _guess_name_and_headline(preamble)

    summary = sections.get("summary") or sections.get("about") or ""
    experience_text = sections.get("experience", "")
    education_text = sections.get("education", "")
    skills_text = sections.get("skills") or sections.get("top skills") or ""

    return {
        "name": name,
        "headline": headline,
        "summary": summary,
        "experience": _parse_experience_blocks(experience_text),
        "education": [ln for ln in education_text.splitlines() if ln.strip()][:15],
        "skills": _parse_skills(skills_text),
        "raw_text": text,
    }
