import pytest
from app.services.csv_normalizer import (
    normalize_rate, normalize_duration, normalize_number, parse_date,
    load_csv_bytes, NormalizationError,
)
from datetime import date


def test_normalize_rate_decimal():
    assert normalize_rate(0.42) == pytest.approx(0.42)


def test_normalize_rate_percent_string():
    assert normalize_rate("42.5%") == pytest.approx(0.425)


def test_normalize_rate_over_1():
    assert normalize_rate(42.5) == pytest.approx(0.425)


def test_normalize_rate_none():
    assert normalize_rate(None) is None


def test_normalize_duration_seconds():
    assert normalize_duration("125.5") == pytest.approx(125.5)


def test_normalize_duration_mm_ss():
    assert normalize_duration("2:05") == pytest.approx(125.0)


def test_normalize_duration_hh_mm_ss():
    assert normalize_duration("1:02:03") == pytest.approx(3723.0)


def test_normalize_number_comma():
    assert normalize_number("1,234") == pytest.approx(1234.0)


def test_normalize_number_empty():
    assert normalize_number("") is None


def test_parse_date_yyyymmdd():
    assert parse_date("20240115") == date(2024, 1, 15)


def test_parse_date_iso():
    assert parse_date("2024-01-15") == date(2024, 1, 15)


def test_parse_date_slash():
    assert parse_date("2024/01/15") == date(2024, 1, 15)


def test_parse_date_invalid():
    assert parse_date("not-a-date") is None


def test_load_csv_bytes_summary():
    csv = b"date,sessions,users\n2024-01-01,100,80\n2024-01-02,120,95\n"
    df = load_csv_bytes(csv, "summary")
    assert "date" in df.columns
    assert "sessions" in df.columns
    assert len(df) == 2


def test_load_csv_bytes_with_comment():
    csv = b"# GA4 Export\n# Period: 2024/01/01\n\ndate,sessions,users\n2024-01-01,100,80\n"
    df = load_csv_bytes(csv, "summary")
    assert len(df) == 1


def test_load_csv_bytes_japanese_columns():
    csv = "日付,セッション数,ユーザー数\n2024-01-01,100,80\n".encode("utf-8")
    df = load_csv_bytes(csv, "summary")
    assert "date" in df.columns
    assert "sessions" in df.columns


def test_load_csv_bytes_missing_required():
    csv = b"sessions,users\n100,80\n"
    with pytest.raises(NormalizationError) as exc_info:
        load_csv_bytes(csv, "summary")
    assert exc_info.value.error_code == "MISSING_REQUIRED_COLUMN"


def test_load_csv_bytes_empty():
    with pytest.raises(NormalizationError) as exc_info:
        load_csv_bytes(b"", "summary")
    assert exc_info.value.error_code == "EMPTY_FILE"
