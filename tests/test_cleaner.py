from __future__ import annotations

from collector.cleaner import PropertyCleaner


def test_clean_text() -> None:
    cleaner = PropertyCleaner()
    cleaned = cleaner.clean_text("  Beautiful    House ")
    assert cleaned == "Beautiful House"


def test_clean_price() -> None:
    cleaner = PropertyCleaner()
    cleaned = cleaner.clean_price("PKR 5,000,000")
    assert cleaned == 5000000.0
