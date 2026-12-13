#!/usr/bin/env python3
"""Fill missing DOI and page metadata in papers.bib using Crossref."""

from __future__ import annotations

import json
import re
import time
import unicodedata
from pathlib import Path
from urllib.error import HTTPError, URLError
from urllib.parse import quote, urlencode
from urllib.request import Request, urlopen


BIB_PATH = Path("_bibliography/papers.bib")
USER_AGENT = "haozhangcn.github.io bibliography metadata updater (mailto:github-actions[bot]@users.noreply.github.com)"
PLACEHOLDER_PAGES = {"1-1", "1--1", "1–1", "1—1"}


def entry_end(text: str, opening: int) -> int:
    """Return the index after a BibTeX entry's matching closing delimiter."""
    opener = text[opening]
    closer = "}" if opener == "{" else ")"
    stack = [closer]
    in_quote = False
    escaped = False
    for index in range(opening + 1, len(text)):
        char = text[index]
        if escaped:
            escaped = False
            continue
        if char == "\\":
            escaped = True
            continue
        if char == '"':
            in_quote = not in_quote
            continue
        if in_quote:
            continue
        if char == "{":
            stack.append("}")
        elif char == "(" and opener == "(":
            stack.append(")")
        elif char in "})":
            if stack and char == stack[-1]:
                stack.pop()
                if not stack:
                    return index + 1
    return len(text)


def bib_entries(text: str):
    for match in re.finditer(r"@([A-Za-z]+)\s*([({])", text):
        end = entry_end(text, match.end() - 1)
        yield match.start(), end, match.group(1).lower(), text[match.start():end]


def read_field(entry: str, field_name: str) -> str | None:
    match = re.search(
        rf"(?im)^\s*{re.escape(field_name)}\s*=\s*", entry
    )
    if not match:
        return None
    start = match.end()
    if start >= len(entry):
        return None
    opening = entry[start]
    if opening in "{\"":
        closing = "}" if opening == "{" else '"'
        depth = 0
        escaped = False
        for index in range(start, len(entry)):
            char = entry[index]
            if escaped:
                escaped = False
                continue
            if char == "\\":
                escaped = True
                continue
            if opening == "{":
                if char == "{":
                    depth += 1
                elif char == closing:
                    depth -= 1
                    if depth == 0:
                        return entry[start + 1:index]
            elif char == closing and index > start:
                return entry[start + 1:index]
        return None
    end = entry.find(",", start)
    return entry[start:end if end >= 0 else len(entry)].strip()


def normalized(value: str) -> str:
    value = re.sub(r"\\[A-Za-z]+\s*", "", value)
    value = value.replace("\\&", "&")
    value = re.sub(r"[{}]", "", value)
    value = unicodedata.normalize("NFKD", value)
    value = "".join(char for char in value if not unicodedata.combining(char))
    return re.sub(r"[^a-z0-9]+", "", value.lower())


def doi_value(value: str | None) -> str:
    if not value:
        return ""
    return re.sub(r"^https?://(?:dx\.)?doi\.org/", "", value.strip(), flags=re.I)


def get_crossref_work(doi: str | None = None, title: str | None = None) -> dict | None:
    if doi:
        url = f"https://api.crossref.org/works/{quote(doi, safe='') }"
    else:
        query = urlencode({"query.bibliographic": title or "", "rows": 5})
        url = f"https://api.crossref.org/works?{query}"
    request = Request(url, headers={"User-Agent": USER_AGENT, "Accept": "application/json"})
    try:
        with urlopen(request, timeout=20) as response:
            message = json.load(response).get("message", {})
    except (HTTPError, URLError, TimeoutError, json.JSONDecodeError) as error:
        print(f"Crossref lookup skipped: {error}")
        return None
    if doi:
        return message
    items = message.get("items", [])
    return next((item for item in items if exact_title_match(title, item)), items[0] if items else None)


def work_year(work: dict) -> int | None:
    for key in ("published-print", "published-online", "published", "issued", "created"):
        date_parts = work.get(key, {}).get("date-parts", [])
        if date_parts and date_parts[0]:
            return date_parts[0][0]
    return None


def first_author_matches(bib_author: str | None, work: dict) -> bool:
    if not bib_author:
        return True
    first_bib_author = bib_author.split(" and ", 1)[0].strip()
    surname = first_bib_author.split(",", 1)[0].strip()
    if "," not in first_bib_author:
        surname = first_bib_author.split()[-1] if first_bib_author else ""
    authors = work.get("author", [])
    if not authors or not surname:
        return False
    return normalized(surname) == normalized(authors[0].get("family", ""))


def exact_title_match(title: str | None, work: dict) -> bool:
    titles = work.get("title", [])
    return bool(title and titles and normalized(title) == normalized(titles[0]))


def set_field(entry: str, field: str, value: str) -> str:
    pattern = re.compile(
        rf"(?im)^(\s*{re.escape(field)}\s*=\s*)(\{{[^\n]*?\}}|\"[^\n]*?\"|[^,\n]+)(\s*,?)"
    )
    match = pattern.search(entry)
    if match:
        return entry[:match.start()] + match.group(1) + "{" + value + "}" + match.group(3) + entry[match.end():]
    closing = max(entry.rfind("}"), entry.rfind(")"))
    if closing < 0:
        return entry
    before = entry[:closing]
    newline = "" if before.endswith("\n") else "\n"
    return before + newline + f"  {field} = {{{value}}},\n" + entry[closing:]


def enrich_entry(entry: str, entry_type: str) -> tuple[str, list[str]]:
    if entry_type not in {"article", "inproceedings", "conference"}:
        return entry, []
    title = read_field(entry, "title")
    if not title:
        return entry, []
    year_raw = read_field(entry, "year")
    year_match = re.search(r"\d{4}", year_raw or "")
    year = int(year_match.group()) if year_match else None
    author = read_field(entry, "author")
    current_doi = doi_value(read_field(entry, "doi"))
    current_pages = read_field(entry, "pages")
    updated = entry
    changes = []

    if current_doi:
        if current_pages and normalized(current_pages) not in {normalized(item) for item in PLACEHOLDER_PAGES}:
            return updated, changes
        work = get_crossref_work(doi=current_doi)
    else:
        work = get_crossref_work(title=title)
        if work and not exact_title_match(title, work):
            work = None
        if work and year and work_year(work) and year != work_year(work):
            work = None
        if work and not first_author_matches(author, work):
            work = None
        if work and work.get("DOI"):
            updated = set_field(updated, "doi", work["DOI"])
            changes.append(f"DOI {work['DOI']}")

    if not work:
        return updated, changes
    current_pages = read_field(updated, "pages")
    page = work.get("page")
    if page and (not current_pages or normalized(current_pages) in {normalized(item) for item in PLACEHOLDER_PAGES}):
        if current_pages != page:
            updated = set_field(updated, "pages", page)
            changes.append(f"pages {page}")
    return updated, changes


def main() -> None:
    text = BIB_PATH.read_text(encoding="utf-8")
    output = []
    cursor = 0
    changed_entries = 0
    for start, end, entry_type, entry in bib_entries(text):
        output.append(text[cursor:start])
        updated, changes = enrich_entry(entry, entry_type)
        output.append(updated)
        cursor = end
        if changes:
            changed_entries += 1
            key = re.match(r"@[A-Za-z]+\s*[({]\s*([^,\s]+)", entry)
            print(f"{key.group(1) if key else 'entry'}: {', '.join(changes)}")
        time.sleep(0.15)
    output.append(text[cursor:])
    new_text = "".join(output)
    if new_text != text:
        BIB_PATH.write_text(new_text, encoding="utf-8")
    print(f"Updated {changed_entries} BibTeX entr{'y' if changed_entries == 1 else 'ies'}.")


if __name__ == "__main__":
    main()
