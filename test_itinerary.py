import csv
from pathlib import Path

def test_itinerary_contract():
    p = Path("data/itinerary.csv")
    assert p.exists()
    with p.open(encoding="utf-8") as f:
        reader = csv.DictReader(f)
        rows = list(reader)
    assert len(rows) == 73
    days = {int(r["day"]) for r in rows}
    assert days == set(range(1, 15))
