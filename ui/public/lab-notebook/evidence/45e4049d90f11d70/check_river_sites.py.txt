import pytest
from river_sites import FREEPORT, VERNALIS, exact, selection


def test_dates_and_code():
    rows = [
        {"Activity_StartDate": d, "USGSpcode": c}
        for d, c in [
            ("2024-12-31", "80154"),
            ("2025-01-01", "80154"),
            ("2026-09-30", "80154"),
            ("2026-10-01", "80154"),
            ("2025-06-01", "63680"),
        ]
    ]
    assert list(selection(rows)) == rows[1:3]


def test_site():
    row = {
        "Location_Identifier": FREEPORT,
        "Location_Name": "SACRAMENTO R A FREEPORT CA",
        "Location_Latitude": "38.45566",
        "Location_Longitude": "-121.5016",
    }
    assert exact(row)
    with pytest.raises(ValueError):
        exact({**row, "Location_Latitude": "38.65"})
    with pytest.raises(ValueError):
        exact({**row, "Location_Identifier": "USGS-other"})
    with pytest.raises(ValueError):
        exact({**row, "Location_Identifier": "USGS-other", "Location_Name": "Mossdale"})
    assert not exact(
        {
            **row,
            "Location_Name": "SAN JOAQUIN R NR VERNALIS CA",
            "Location_Identifier": VERNALIS,
        }
    )
