"""Links: checking them, finding them in a text and knowing which site they belong to.

License: GPL-3.0-or-later (see LICENSE).
"""
import re
from contextlib import suppress
from pathlib import Path
from urllib.parse import urlparse

from .config import SOCIAL_DOMAINS, YOUTUBE_HOSTS

MAX_LINK = 2048
MAX_FILE_BYTES = 5_000_000


def _is_clean(text):
    """A link has a reasonable length and no spaces or control characters."""
    return len(text) <= MAX_LINK and not any(ch.isspace() or ord(ch) < 32 or ord(ch) == 127 for ch in text)


def normalize_link(text):
    """Returns the link with a lowercase http(s) scheme, or None if it is not a full link."""
    text = str(text).strip()
    match = re.match(r"^(https?://)", text, re.IGNORECASE)
    if not match or not _is_clean(text):
        return None
    return match.group(1).lower() + text[match.end():]


def fix_link(text):
    """Returns the link ready to download, or None if it does not look like one.
    Links pasted without https:// (youtube.com/..., youtu.be/...) get it added."""
    text = text.strip()
    full = normalize_link(text)
    if full:
        return full
    if _is_clean(text) and re.match(r"^[\w-]+(\.[\w-]+)+(/\S*)?$", text):
        return "https://" + text
    return None


def clean_lines(text):
    """Lines of the text without the spaces around them; empty ones are skipped."""
    return [line.strip() for line in text.splitlines() if line.strip()]


def keep_failed_lines(text, failed_urls):
    """Returns the original lines whose normalized link failed, keeping their order
    and spelling so the name boxes still match."""
    failed = set(failed_urls)
    return [line for line in clean_lines(text) if fix_link(line) in failed]


def extract_links(text):
    """Keeps only the web links of a pasted text, one per item.
    Removes anything around them, such as the date and name that Telegram adds
    ("[27/11/2026 12:53] Juan: https://..."). Returns [] if there is no link."""
    links = re.findall(r"https?://[^\s,;<>\"']+", text, re.IGNORECASE)
    fixed = (fix_link(link.rstrip(".,;:)]}>\"'")) for link in links)
    return [link for link in fixed if link]


def remove_repeated_links(lines):
    """Removes lines that point to the same link after adding https:// or lowering the scheme."""
    seen = set()
    unique = []
    for line in lines:
        key = fix_link(line) or line
        if key in seen:
            continue
        seen.add(key)
        unique.append(line)
    return unique


def _decode_text(path):
    for encoding in ("utf-8-sig", "utf-16"):
        with suppress(UnicodeError):
            return path.read_text(encoding=encoding)
    return ""


def _read_text(path):
    """Text of the file in UTF-8 or UTF-16, or "" if it cannot be read."""
    try:
        return _decode_text(path) if path.stat().st_size <= MAX_FILE_BYTES else ""
    except OSError:
        return ""


def read_links_file(path):
    """Reads links from a text file: full URLs or bare domains, one per line."""
    links = []
    for line in clean_lines(_read_text(Path(path))):
        links += extract_links(line) or [link for link in [fix_link(line)] if link]
    return links


def shorten_link(url, size=30):
    text = re.sub(r"^https?://(www\.)?", "", url)
    return text if len(text) <= size else text[:size - 1] + "…"


def _get_host(url):
    try:
        return (urlparse(url).hostname or "").lower()
    except ValueError:
        return ""


def _belongs_to(host, domains):
    return any(host == domain or host.endswith("." + domain) for domain in domains)


def is_social(url):
    return _belongs_to(_get_host(url), SOCIAL_DOMAINS)


def is_youtube(url):
    return _belongs_to(_get_host(url), YOUTUBE_HOSTS)
