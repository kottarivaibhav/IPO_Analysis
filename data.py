"""Fictional fixtures. Dates are relative to the fixed December 2026 snapshot."""
from datetime import date, timedelta

SNAPSHOT = date(2026, 12, 23)


def load_ipos():
    # Company, sector, open day, close day, listing day, floor, cap, lot,
    # issue size (crore), QIB, NII, retail, total. Totals are independent.
    rows = [
        ("Asterline Energy", "Renewables", 21, 23, 29, 310, 326, 46, 1420, 8.42, 5.31, 2.17, 5.43),
        ("Orbito Health", "Healthcare", 22, 24, 30, 184, 193, 77, 780, 2.16, 3.74, 1.32, 2.10),
        ("Cedarwave Systems", "Technology", 23, 28, 31, 525, 550, 27, 2150, 0.43, 1.28, 0.86, 0.71),
        ("Meridian Looms", "Textiles", 28, 30, 36, 120, 126, 119, 465, None, None, None, None),
        ("Bluefern Logistics", "Transport", 29, 31, 37, 236, 248, 60, 925, None, None, None, None),
        ("Northbay Circuits", "Electronics", 17, 21, 24, 1180, 1240, 12, 1875, 18.6, 9.2, 4.1, 12.12),
        ("Copperleaf Foods", "Consumer", 10, 14, 17, 214, 225, 66, 640, 5.8, 3.6, 2.4, 4.28),
        ("Summit Arc Infra", "Infrastructure", 8, 10, 15, 88, 92, 163, 1120, 6.3, 4.7, 1.8, 4.49),
    ]
    result = []
    for name, sector, start, end, listing, low, high, lot, size, *subs in rows:
        opening, closing, listed = [date(2026, 12, 1) + timedelta(days=i-1)
                                    for i in (start, end, listing)]
        status = ("Upcoming" if SNAPSHOT < opening else "Open" if SNAPSHOT <= closing
                  else "Closed" if SNAPSHOT < listed else "Listed")
        result.append(dict(name=name, sector=sector, opening=opening, closing=closing,
                           listed=listed, low=low, high=high, lot=lot, size=size,
                           subs=subs, status=status))
    return result
