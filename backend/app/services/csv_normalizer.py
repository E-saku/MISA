"""
CSVの前処理・正規化サービス
- エンコーディング自動検出
- コメント行・空行の除去
- 列名のマッピング（ゆらぎ対応）
- 数値・日付の正規化
"""

import io
import re
from datetime import date
from typing import Any, Optional
import chardet
import pandas as pd

from app.utils.csv_mappings import (
    CSV_TYPE_MAP,
    REQUIRED_COLUMNS,
    build_reverse_map,
    normalize_col,
)


class NormalizationError(Exception):
    """正規化中に発生するエラー"""
    def __init__(self, error_code: str, message: str, row: Optional[int] = None, column: Optional[str] = None, raw_value: Optional[str] = None):
        self.error_code = error_code
        self.message = message
        self.row = row
        self.column = column
        self.raw_value = raw_value
        super().__init__(message)


def detect_encoding(raw_bytes: bytes) -> str:
    result = chardet.detect(raw_bytes)
    encoding = result.get("encoding") or "utf-8"
    # Shift-JIS系の正規化
    if encoding.lower() in ("shift_jis", "shift-jis", "sjis", "cp932"):
        return "cp932"
    return encoding


def strip_comment_lines(text: str) -> str:
    """#で始まる行と先頭の空行を除去"""
    lines = text.splitlines()
    cleaned = []
    header_found = False
    for line in lines:
        stripped = line.strip()
        if not header_found:
            if stripped.startswith("#") or stripped == "":
                continue
            header_found = True
        cleaned.append(line)
    return "\n".join(cleaned)


def normalize_rate(value: Any) -> Optional[float]:
    """パーセント表記または小数の率を0〜1の小数に正規化"""
    if value is None or (isinstance(value, float) and pd.isna(value)):
        return None
    s = str(value).strip().replace(",", "")
    if s.endswith("%"):
        try:
            return float(s[:-1]) / 100.0
        except ValueError:
            return None
    try:
        v = float(s)
        # 1超の値は%として扱う
        if v > 1.0:
            return v / 100.0
        return v
    except ValueError:
        return None


def normalize_duration(value: Any) -> Optional[float]:
    """MM:SS または秒数を秒（float）に正規化"""
    if value is None or (isinstance(value, float) and pd.isna(value)):
        return None
    s = str(value).strip().replace(",", "")
    if ":" in s:
        parts = s.split(":")
        try:
            if len(parts) == 2:
                return float(parts[0]) * 60 + float(parts[1])
            elif len(parts) == 3:
                return float(parts[0]) * 3600 + float(parts[1]) * 60 + float(parts[2])
        except ValueError:
            return None
    try:
        return float(s)
    except ValueError:
        return None


def normalize_number(value: Any) -> Optional[float]:
    """数値文字列をfloatに変換（カンマ・スペース除去）"""
    if value is None or (isinstance(value, float) and pd.isna(value)):
        return None
    s = str(value).strip().replace(",", "").replace(" ", "")
    if s in ("", "-", "(not set)"):
        return None
    try:
        return float(s)
    except ValueError:
        return None


def parse_date(value: Any) -> Optional[date]:
    """YYYYMMDD または YYYY-MM-DD または YYYY/MM/DD を dateに変換"""
    if value is None or (isinstance(value, float) and pd.isna(value)):
        return None
    s = str(value).strip()
    for fmt in ("%Y%m%d", "%Y-%m-%d", "%Y/%m/%d"):
        try:
            return date.fromisoformat(s) if fmt == "%Y-%m-%d" else __import__("datetime").datetime.strptime(s, fmt).date()
        except ValueError:
            continue
    return None


def load_csv_bytes(raw_bytes: bytes, csv_type: str) -> pd.DataFrame:
    """
    CSVバイト列を読み込み、内部キーにマッピングされたDataFrameを返す。
    エラーは NormalizationError として raise する。
    """
    if len(raw_bytes) == 0:
        raise NormalizationError("EMPTY_FILE", "アップロードされたCSVにデータが含まれていません。")

    # エンコーディング検出
    encoding = detect_encoding(raw_bytes)
    try:
        text = raw_bytes.decode(encoding, errors="replace")
    except Exception:
        raise NormalizationError(
            "ENCODING_ERROR",
            "ファイルの文字コードが読み取れません。UTF-8またはShift-JISで保存してください。",
        )

    # コメント行除去
    cleaned_text = strip_comment_lines(text)
    if not cleaned_text.strip():
        raise NormalizationError("EMPTY_FILE", "アップロードされたCSVにデータが含まれていません。")

    try:
        df = pd.read_csv(io.StringIO(cleaned_text), dtype=str)
    except Exception as e:
        raise NormalizationError("PARSE_ERROR", f"CSVの読み込みに失敗しました: {str(e)}")

    if df.empty:
        raise NormalizationError("EMPTY_FILE", "CSVにデータ行が含まれていません。")

    # 列名正規化 → 内部キーマッピング
    column_map = CSV_TYPE_MAP.get(csv_type)
    if not column_map:
        raise NormalizationError("INVALID_CSV_TYPE", f"未知のCSV種別です: {csv_type}")

    reverse_map = build_reverse_map(column_map)
    rename_dict = {}
    for col in df.columns:
        norm = normalize_col(col)
        if norm in reverse_map:
            rename_dict[col] = reverse_map[norm]

    df = df.rename(columns=rename_dict)

    # 必須列チェック
    required = REQUIRED_COLUMNS.get(csv_type, [])
    missing = [r for r in required if r not in df.columns]
    if missing:
        label_map = {
            "date": "日付",
            "sessions": "セッション数",
            "users": "ユーザー数",
            "channel_group": "チャネルグループ",
            "landing_page": "ランディングページ",
            "device_category": "デバイスカテゴリ",
            "event_name": "イベント名",
            "event_count": "イベント数",
        }
        missing_labels = [label_map.get(m, m) for m in missing]
        raise NormalizationError(
            "MISSING_REQUIRED_COLUMN",
            f"必須列が見つかりません: {', '.join(missing_labels)}。GA4からエクスポートしたCSVを使ってください。",
        )

    return df


def normalize_summary_df(df: pd.DataFrame) -> tuple[pd.DataFrame, list[dict]]:
    """summaryのDataFrameを正規化して返す"""
    errors = []
    rows = []

    for idx, row in df.iterrows():
        row_num = int(idx) + 2  # ヘッダー行込みの行番号
        parsed = {}

        # date
        d = parse_date(row.get("date"))
        if d is None:
            errors.append({
                "row": row_num, "column": "日付", "error_code": "INVALID_DATE_FORMAT",
                "message": f"{row_num}行目の「日付」の値 \"{row.get('date')}\" が正しい日付形式ではありません（例: 2024-01-01）",
                "raw_value": str(row.get("date")),
            })
            continue
        parsed["date"] = d

        # 数値列
        num_cols = {
            "sessions": "セッション数",
            "users": "ユーザー数",
            "new_users": "新規ユーザー数",
            "pageviews": "ページビュー数",
            "conversions": "コンバージョン数",
        }
        skip_row = False
        for key, label in num_cols.items():
            if key not in df.columns:
                continue
            v = normalize_number(row.get(key))
            if row.get(key) is not None and str(row.get(key)).strip() not in ("", "nan") and v is None:
                errors.append({
                    "row": row_num, "column": label, "error_code": "INVALID_NUMBER",
                    "message": f"{row_num}行目の「{label}」に数字以外の値が入っています（値: '{row.get(key)}'）",
                    "raw_value": str(row.get(key)),
                })
                skip_row = True
            elif v is not None and v < 0:
                errors.append({
                    "row": row_num, "column": label, "error_code": "NEGATIVE_VALUE",
                    "message": f"{row_num}行目の「{label}」が負の値です（値: {v}）",
                    "raw_value": str(row.get(key)),
                })
                skip_row = True
            else:
                parsed[key] = int(v) if v is not None else None

        if skip_row:
            continue

        # 率・時間列
        for key, label in [("bounce_rate", "直帰率"), ("conversion_rate", "コンバージョン率")]:
            if key not in df.columns:
                continue
            v = normalize_rate(row.get(key))
            parsed[key] = v

        if "avg_session_duration_sec" in df.columns:
            v = normalize_duration(row.get("avg_session_duration_sec"))
            parsed["avg_session_duration_sec"] = v

        if "revenue" in df.columns:
            v = normalize_number(row.get("revenue"))
            parsed["revenue"] = v

        rows.append(parsed)

    result_df = pd.DataFrame(rows) if rows else pd.DataFrame()
    return result_df, errors


def normalize_channel_df(df: pd.DataFrame) -> tuple[pd.DataFrame, list[dict]]:
    """channelsのDataFrameを正規化"""
    errors = []
    rows = []
    for idx, row in df.iterrows():
        row_num = int(idx) + 2
        ch = str(row.get("channel_group", "")).strip()
        if not ch or ch in ("(not set)", "nan"):
            continue
        parsed = {"channel_group": ch}

        for key, label in [("sessions", "セッション数"), ("users", "ユーザー数"), ("new_users", "新規ユーザー数"), ("conversions", "コンバージョン数")]:
            if key not in df.columns:
                continue
            v = normalize_number(row.get(key))
            parsed[key] = int(v) if v is not None else None

        for key, label in [("bounce_rate", "直帰率"), ("conversion_rate", "コンバージョン率")]:
            if key not in df.columns:
                continue
            parsed[key] = normalize_rate(row.get(key))

        if "avg_session_duration_sec" in df.columns:
            parsed["avg_session_duration_sec"] = normalize_duration(row.get("avg_session_duration_sec"))

        if "revenue" in df.columns:
            v = normalize_number(row.get("revenue"))
            parsed["revenue"] = v

        rows.append(parsed)

    return pd.DataFrame(rows) if rows else pd.DataFrame(), errors


def normalize_landing_page_df(df: pd.DataFrame) -> tuple[pd.DataFrame, list[dict]]:
    errors = []
    rows = []
    for idx, row in df.iterrows():
        row_num = int(idx) + 2
        lp = str(row.get("landing_page", "")).strip()
        if not lp or lp in ("(not set)", "nan", ""):
            continue
        parsed = {"landing_page": lp[:2000]}

        for key in ["sessions", "users", "new_users", "conversions"]:
            if key not in df.columns:
                continue
            v = normalize_number(row.get(key))
            parsed[key] = int(v) if v is not None else None

        for key in ["bounce_rate", "conversion_rate"]:
            if key not in df.columns:
                continue
            parsed[key] = normalize_rate(row.get(key))

        if "avg_session_duration_sec" in df.columns:
            parsed["avg_session_duration_sec"] = normalize_duration(row.get("avg_session_duration_sec"))

        if "revenue" in df.columns:
            v = normalize_number(row.get("revenue"))
            parsed["revenue"] = v

        rows.append(parsed)
    return pd.DataFrame(rows) if rows else pd.DataFrame(), errors


def normalize_device_df(df: pd.DataFrame) -> tuple[pd.DataFrame, list[dict]]:
    errors = []
    rows = []
    for idx, row in df.iterrows():
        row_num = int(idx) + 2
        dev = str(row.get("device_category", "")).strip().lower()
        if not dev or dev in ("(not set)", "nan", ""):
            continue
        parsed = {"device_category": dev}

        for key in ["sessions", "users", "new_users", "conversions"]:
            if key not in df.columns:
                continue
            v = normalize_number(row.get(key))
            parsed[key] = int(v) if v is not None else None

        for key in ["bounce_rate", "conversion_rate"]:
            if key not in df.columns:
                continue
            parsed[key] = normalize_rate(row.get(key))

        if "avg_session_duration_sec" in df.columns:
            parsed["avg_session_duration_sec"] = normalize_duration(row.get("avg_session_duration_sec"))

        if "revenue" in df.columns:
            v = normalize_number(row.get("revenue"))
            parsed["revenue"] = v

        rows.append(parsed)
    return pd.DataFrame(rows) if rows else pd.DataFrame(), errors


def normalize_event_df(df: pd.DataFrame) -> tuple[pd.DataFrame, list[dict]]:
    errors = []
    rows = []
    for idx, row in df.iterrows():
        row_num = int(idx) + 2
        event = str(row.get("event_name", "")).strip()
        if not event or event in ("(not set)", "nan", ""):
            continue
        parsed = {"event_name": event}

        v = normalize_number(row.get("event_count"))
        parsed["event_count"] = int(v) if v is not None else None

        if "users" in df.columns:
            v = normalize_number(row.get("users"))
            parsed["users"] = int(v) if v is not None else None

        if "events_per_user" in df.columns:
            parsed["events_per_user"] = normalize_number(row.get("events_per_user"))

        rows.append(parsed)
    return pd.DataFrame(rows) if rows else pd.DataFrame(), errors


NORMALIZER_MAP = {
    "summary": normalize_summary_df,
    "channels": normalize_channel_df,
    "landing_pages": normalize_landing_page_df,
    "devices": normalize_device_df,
    "events": normalize_event_df,
}
