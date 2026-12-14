from sec_edgar_mcp.tools.base import latest_fact


def test_quarter_beats_year_to_date_on_same_end():
    # Tesla NetIncomeLoss, Company Facts, 10-Q for Q3 2026
    rows = [
        {"start": "2026-01-01", "end": "2026-09-30", "val": 2378000000, "filed": "2026-10-23", "fp": "Q3"},
        {"start": "2026-07-01", "end": "2026-09-30", "val": 787000000, "filed": "2026-10-23", "fp": "Q3"},
    ]
    assert latest_fact(rows)["val"] == 787000000
    assert latest_fact(list(reversed(rows)))["val"] == 787000000


def test_later_filing_wins_for_same_period():
    rows = [
        {"start": "2025-01-01", "end": "2025-12-31", "val": 10, "filed": "2026-02-01"},
        {"start": "2025-01-01", "end": "2025-12-31", "val": 12, "filed": "2026-08-01"},
    ]
    assert latest_fact(rows)["val"] == 12


def test_instant_rows_without_start_and_empty_input():
    rows = [{"end": "2026-09-30", "val": 5, "filed": "2026-10-23"}, {"end": "2026-06-30", "val": 4, "filed": "2026-07-23"}]
    assert latest_fact(rows)["val"] == 5
    assert latest_fact([]) is None
