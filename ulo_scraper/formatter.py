"""Formats the scraped data into different output formats."""

import json
import csv
from io import StringIO
from enum import Enum

class OutputFormat(str, Enum):
    JSON = "json"
    MARKDOWN = "md"
    TEXT = "txt"
    CSV = "csv"

def _format_json(data: list[dict]) -> str:
    """Formats the data as a JSON string."""
    return json.dumps(data, indent=4)

def _format_markdown(data: list[dict]) -> str:
    """Formats the data as a Markdown string."""
    markdown_lines = []
    for item in data:
        markdown_lines.append(f"# Unit: {item.get('title', item.get('url'))}")
        markdown_lines.append(f"**URL:** {item.get('url')}")
        markdown_lines.append(f"**Outline Year:** {item.get('outline_year', 'Not Found')}")
        markdown_lines.append("## Learning Outcomes")
        markdown_lines.append(item.get('learning_outcomes', 'Not Found'))
        markdown_lines.append("## Assessment Summary")
        markdown_lines.append(item.get('assessment_summary', 'Not Found'))
        markdown_lines.append("\n---\n")
    return "\n".join(markdown_lines)

def _format_text(data: list[dict]) -> str:
    """Formats the data as a plain text string."""
    text_lines = []
    for item in data:
        text_lines.append(f"Unit: {item.get('title', item.get('url'))}")
        text_lines.append(f"URL: {item.get('url')}")
        text_lines.append(f"Outline Year: {item.get('outline_year', 'Not Found')}")
        text_lines.append("\n--- Learning Outcomes ---")
        text_lines.append(item.get('learning_outcomes', 'Not Found'))
        text_lines.append("\n--- Assessment Summary ---")
        text_lines.append(item.get('assessment_summary', 'Not Found'))
        text_lines.append("\n========================================\n")
    return "\n".join(text_lines)

def _format_csv(data: list[dict]) -> str:
    """Formats the data as a CSV string."""
    fields = ["url", "title", "outline_year", "learning_outcomes", "assessment_summary"]
    buf = StringIO()
    writer = csv.DictWriter(buf, fieldnames=fields, extrasaction="ignore")
    writer.writeheader()
    for row in data:
        writer.writerow({k: row.get(k, "") for k in fields})
    return buf.getvalue()

def format_output(data: list[dict], output_format: OutputFormat) -> str:
    """Formats the scraped data into the specified output format."""
    if output_format == OutputFormat.JSON:
        return _format_json(data)
    elif output_format == OutputFormat.MARKDOWN:
        return _format_markdown(data)
    elif output_format == OutputFormat.TEXT:
        return _format_text(data)
    elif output_format == OutputFormat.CSV:
        return _format_csv(data)
    else:
        raise ValueError(f"Unsupported output format: {output_format}")