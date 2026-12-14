"""Base utilities for SEC EDGAR tools."""

import math
from datetime import date, datetime
from typing import Any, Dict, Optional

from ..core.client import EdgarClient

ToolResponse = Dict[str, Any]


def json_safe(value: Any) -> Any:
    """Replace NaN and infinities with None so the payload is valid JSON.

    Statement tables come from DataFrames where a missing cell is NaN, and
    json.dumps writes those as bare NaN, which no JSON parser accepts.
    """
    if isinstance(value, dict):
        return {key: json_safe(item) for key, item in value.items()}
    if isinstance(value, (list, tuple)):
        return [json_safe(item) for item in value]
    if isinstance(value, float) and not math.isfinite(value):
        return None
    return value


class BaseTools:
    """Base class with common utilities for all tool classes."""

    def __init__(self):
        self.client = EdgarClient()

    def _parse_date(self, date_value) -> Optional[datetime]:
        """Parse a date value to datetime."""
        if date_value is None:
            return None
        if isinstance(date_value, datetime):
            return date_value
        if isinstance(date_value, date):
            return datetime.combine(date_value, datetime.min.time())
        if isinstance(date_value, str):
            try:
                return datetime.fromisoformat(date_value.replace("Z", "+00:00"))
            except ValueError:
                return None
        return None

    def _format_date(self, date_value) -> str:
        """Format a date value to ISO string."""
        if hasattr(date_value, "isoformat"):
            return date_value.isoformat()
        return str(date_value)

    def _find_filing(self, filings, accession_number: str):
        """Find a filing by accession number."""
        clean_accession = accession_number.replace("-", "")
        for filing in filings:
            if filing.accession_number.replace("-", "") == clean_accession:
                return filing
        return None

    def _build_sec_url(self, cik: str, accession_number: str) -> str:
        """Build SEC URL for a filing."""
        clean_accession = accession_number.replace("-", "")
        return f"https://www.sec.gov/Archives/edgar/data/{cik}/{clean_accession}/{accession_number}.txt"

    def _create_filing_reference(
        self, filing, cik: str, form_type: str, period_days: Optional[int] = None
    ) -> Dict[str, Any]:
        """Create a standard filing reference dict."""
        ref: Dict[str, Any] = {
            "filing_date": self._format_date(filing.filing_date),
            "accession_number": filing.accession_number,
            "form_type": form_type,
            "sec_url": self._build_sec_url(cik, filing.accession_number),
            "data_source": f"SEC EDGAR Filing {filing.accession_number}",
            "disclaimer": "All data extracted directly from SEC EDGAR filing with exact precision.",
        }
        if period_days:
            ref["period_analyzed"] = f"Last {period_days} days from {datetime.now().strftime('%Y-%m-%d')}"
        return ref


def latest_fact(unit_data):
    """Pick the most recent Company Facts row for a concept.

    Several rows can share the same ``end``: a 3-month and a year-to-date value,
    and restatements filed later. Prefer the latest ``end``, then the latest
    ``filed``, then the latest ``start`` (the shortest duration, so a quarter wins
    over its year-to-date row).
    """
    if not unit_data:
        return None
    return max(unit_data, key=lambda x: (x.get("end", ""), x.get("filed", ""), x.get("start", "")))
