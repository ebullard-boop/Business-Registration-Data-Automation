"""
Scrape the Ohio SOS Business Reports page for downloadable report links.
"""

import re
import mimetypes
from urllib.parse import urljoin, urlparse

import requests
from bs4 import BeautifulSoup

BASE_URL = "https://www.ohiosos.gov"
REPORTS_URL = f"{BASE_URL}/business/business-reports"

HEADERS = {
    "User-Agent": (
        "Mozilla/5.0 (Windows NT 10.0; Win64; x64) "
        "AppleWebKit/537.36 (KHTML, like Gecko) "
        "Chrome/124.0 Safari/537.36"
    ),
    "Accept": "text/html,application/xhtml+xml,application/xml;q=0.9,*/*;q=0.8",
    "Accept-Language": "en-US,en;q=0.9",
}

# File extensions that indicate a downloadable report
DOWNLOAD_EXTENSIONS = {".csv", ".zip", ".xlsx", ".xls", ".txt", ".pdf"}


def fetch_report_links() -> list[tuple[str, str]]:
    """Return list of (filename, absolute_url) for all report download links."""
    resp = requests.get(REPORTS_URL, headers=HEADERS, timeout=30)
    resp.raise_for_status()

    soup = BeautifulSoup(resp.text, "html.parser")

    # Look for links whose href ends with a known download extension,
    # or that are inside a section with "report" / "download" in the heading.
    links: list[tuple[str, str]] = []
    seen_urls: set[str] = set()

    for anchor in soup.find_all("a", href=True):
        href: str = anchor["href"]
        parsed = urlparse(href if href.startswith("http") else urljoin(BASE_URL, href))
        path = parsed.path.lower()
        ext = _extension(path)

        if ext not in DOWNLOAD_EXTENSIONS:
            continue

        absolute_url = urljoin(BASE_URL, href)
        if absolute_url in seen_urls:
            continue
        seen_urls.add(absolute_url)

        filename = _safe_filename(parsed.path)
        links.append((filename, absolute_url))

    if not links:
        raise RuntimeError(
            f"No downloadable report links found on {REPORTS_URL}. "
            "The page structure may have changed."
        )

    return links


def download_file(url: str) -> tuple[bytes, str]:
    """Download a file and return (content_bytes, content_type)."""
    resp = requests.get(url, headers=HEADERS, timeout=120, stream=True)
    resp.raise_for_status()

    content_type = resp.headers.get("Content-Type", "application/octet-stream").split(";")[0]
    content = resp.content
    return content, content_type


def _extension(path: str) -> str:
    parts = path.rsplit(".", 1)
    return f".{parts[-1]}" if len(parts) == 2 else ""


def _safe_filename(path: str) -> str:
    """Extract a filesystem-safe filename from a URL path."""
    name = path.rstrip("/").rsplit("/", 1)[-1]
    # Replace any character that isn't alphanumeric, dash, underscore, or dot
    name = re.sub(r"[^\w.\-]", "_", name)
    return name or "report"
