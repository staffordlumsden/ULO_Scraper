"Core scraping logic for the ULO Scraper."

import requests
from requests.adapters import HTTPAdapter
from urllib3.util.retry import Retry
from bs4 import BeautifulSoup
from urllib.parse import urljoin
from rich.status import Status
import re

# Set up a robust requests session
_session = requests.Session()
_retry = Retry(
    total=3, 
    backoff_factor=0.3,
    status_forcelist=[429, 500, 502, 503, 504],
    allowed_methods=["GET"]
)
_adapter = HTTPAdapter(max_retries=_retry)
_session.mount("http://", _adapter)
_session.mount("https://", _adapter)

def get_soup(url: str, status: Status) -> BeautifulSoup:
    """Fetches a URL using the robust session and returns a BeautifulSoup object."""
    resp = _session.get(url, timeout=(5, 10)) # (connect, read) timeout
    resp.raise_for_status()
    return BeautifulSoup(resp.text, "html.parser")

def _get_unit_level(url: str) -> int:
    """Extracts the numeric level from a unit URL."""
    match = re.search(r'(LAWS|PHIL)(\d)\d{3}', url, re.IGNORECASE)
    if match:
        return int(match.group(2)) * 1000
    return 0

def scrape_unit_page(unit_url: str, unit_title: str, status: Status) -> dict | None:
    """Scrapes a single unit page for learning outcomes and assessment summary."""
    try:
        status.update(f"Scraping unit page: [cyan]{unit_title}[/cyan]")
        soup = get_soup(unit_url, status)
        data = {"url": unit_url, "title": unit_title, "learning_outcomes": "", "assessment_summary": "", "outline_year": ""}

        learning_outcomes_div = soup.find("div", class_="Learning_outcomes") or soup.find("div", id="outcomes")
        if learning_outcomes_div:
            data["learning_outcomes"] = "\n".join([li.get_text(strip=True) for li in learning_outcomes_div.find_all("li")])

        outline_link, year_status = None, ""
        current_year_table = soup.select_one("#currentOutlines table.table--unit-availability")
        if current_year_table and "2025" in current_year_table.get_text():
            link_tag = current_year_table.select_one('a.js-analytics-link-list-link')
            if link_tag:
                outline_link, year_status = link_tag['href'], "Current Year (2025)"
        if not outline_link:
            archived_outlines_div = soup.select_one("#archivedOutlines")
            if archived_outlines_div and (link_tag := archived_outlines_div.select_one('a')):
                outline_link, year_status = link_tag['href'], "Previous Year"
        data["outline_year"] = year_status

        if outline_link:
            full_outline_url = urljoin(unit_url, outline_link)
            status.update(f"Fetching outline: [cyan]{full_outline_url}[/cyan]")
            outline_soup = get_soup(full_outline_url, status)
            assessment_summary_div = outline_soup.find("div", class_="assessmentSummary")
            if assessment_summary_div:
                data["assessment_summary"] = assessment_summary_div.get_text(strip=True, separator="\n\n")
            else:
                summary_heading = outline_soup.find(["h3", "h4"], string=re.compile(r'ASSESSMENT SUMMARY', re.IGNORECASE))
                if summary_heading:
                    summary_parts = [p.get_text(strip=True) for p in summary_heading.find_next_siblings("p")]
                    data["assessment_summary"] = "\n\n".join(summary_parts)
        return data

    except Exception as e:
        status.console.print(f"[yellow]\nCould not process {unit_title}: {e}[/yellow]")
        return None

def scrape_site(start_url: str, link_selector: str, level: str, status: Status) -> list[dict]:
    """Crawls a site and scrapes data from linked pages."""
    try:
        status.update(f"Finding links on [cyan]{start_url}[/cyan] using selector [magenta]'{link_selector}'[/magenta]")
        soup = get_soup(start_url, status)
        unit_data = []
        url_pattern = re.compile(r'(.*/units/[A-Z]+\d{4})', re.IGNORECASE)

        for link in soup.select(link_selector):
            href = link.get('href')
            if href and (match := url_pattern.match(full_url := urljoin(start_url, href))):
                truncated_url = match.group(1)
                if not any(d['url'] == truncated_url for d in unit_data):
                    unit_data.append({"url": truncated_url, "title": link.get_text(strip=True)})
        
        if not unit_data:
            raise ValueError("No links found with the provided selector.")

        if level != "All":
            level_int = int(level)
            unit_data = [d for d in unit_data if _get_unit_level(d['url']) == level_int]

        status.console.print(f"Found {len(unit_data)} unique unit pages to scrape for the selected level.")
        
        results = []
        for i, unit in enumerate(unit_data):
            try:
                status.update(f"Processing {i+1}/{len(unit_data)}: {unit['title']}")
                scraped = scrape_unit_page(unit['url'], unit['title'], status)
                if scraped:
                    results.append(scraped)
            except KeyboardInterrupt:
                status.console.print("\n[yellow]Skip requested. Moving to the next unit...[/yellow]")
                continue
        return results

    except Exception as e:
        status.console.print(f"[bold red]\nAn error occurred during scraping: {e}[/bold red]")
        return []