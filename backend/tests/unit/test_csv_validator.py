import pytest
from app.services.csv_normalizer import (
    load_csv_bytes, normalize_summary_df, NormalizationError
)


def test_summary_valid_rows():
    csv = b"date,sessions,users,bounce_rate\n2024-01-01,100,80,0.42\n2024-01-02,120,95,45%\n"
    df_raw = load_csv_bytes(csv, "summary")
    df, errors = normalize_summary_df(df_raw)
    assert len(errors) == 0
    assert len(df) == 2
    # bounce_rate が 0〜1 に正規化されているか
    assert float(df.iloc[1]["bounce_rate"]) == pytest.approx(0.45)


def test_summary_invalid_session_number():
    csv = b"date,sessions,users\n2024-01-01,abc,80\n"
    df_raw = load_csv_bytes(csv, "summary")
    df, errors = normalize_summary_df(df_raw)
    assert any(e["error_code"] == "INVALID_NUMBER" for e in errors)


def test_summary_negative_value():
    csv = b"date,sessions,users\n2024-01-01,-5,80\n"
    df_raw = load_csv_bytes(csv, "summary")
    df, errors = normalize_summary_df(df_raw)
    assert any(e["error_code"] == "NEGATIVE_VALUE" for e in errors)


def test_channels_requires_channel_group():
    csv = b"sessions,users\n100,80\n"
    with pytest.raises(NormalizationError) as exc_info:
        load_csv_bytes(csv, "channels")
    assert exc_info.value.error_code == "MISSING_REQUIRED_COLUMN"


def test_events_valid():
    csv = b"eventName,eventCount,users\npage_view,5000,1200\npurchase,50,48\n"
    df_raw = load_csv_bytes(csv, "events")
    assert "event_name" in df_raw.columns
    assert "event_count" in df_raw.columns
