"""Shared helpers for the Streamlit frontend."""

import json
import streamlit as st


def parse_response(resp, default=None):
    """Safely parse JSON from an API response."""
    if resp is None:
        return default
    if resp.status_code != 200:
        return default
    try:
        return resp.json()
    except (json.JSONDecodeError, ValueError):
        return default


def get_skill_match_score(reports: list) -> float:
    """Extract skill match percentage from the latest skill gap report."""
    if not reports:
        return 0.0
    report = reports[0].get("report")
    if isinstance(report, str):
        try:
            report = json.loads(report)
        except json.JSONDecodeError:
            return 0.0
    if not isinstance(report, dict):
        return 0.0
    try:
        return float(report.get("skill_match_percentage", 0) or 0)
    except (TypeError, ValueError):
        return 0.0


def format_sources(sources) -> str:
    """Format chat sources for display."""
    if not sources:
        return ""
    if isinstance(sources, list):
        return ", ".join(str(s) for s in sources if s)
    return str(sources)


def truncate(text: str, max_len: int = 80) -> str:
    text = text or ""
    if len(text) <= max_len:
        return text
    return text[:max_len] + "..."
