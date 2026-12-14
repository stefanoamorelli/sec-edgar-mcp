from sec_edgar_mcp.tools.company import CompanyTools


def test_prefers_full_year_over_later_ytd():
    data = [
        {"end": "2023-12-31", "val": 15, "fp": "FY", "form": "10-K", "filed": "2024-01-25"},
        {"end": "2024-09-30", "val": 9, "fp": "Q3", "form": "10-Q", "filed": "2024-10-23"},
    ]
    assert CompanyTools._latest_fact(data)["val"] == 15


def test_same_end_prefers_latest_filing():
    data = [
        {"end": "2023-12-31", "val": 1, "fp": "FY", "form": "10-K", "filed": "2024-01-25"},
        {"end": "2023-12-31", "val": 2, "fp": "FY", "form": "10-K/A", "filed": "2024-06-01"},
    ]
    assert CompanyTools._latest_fact(data)["val"] == 2


def test_falls_back_without_annual():
    data = [{"end": "2024-03-31", "val": 3, "fp": "Q1", "form": "10-Q", "filed": "2024-05-01"}]
    assert CompanyTools._latest_fact(data)["val"] == 3
