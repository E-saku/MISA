"""
GA4 CSV列名ゆらぎ対応のマッピング辞書
内部キー -> 許容される列名のリスト（正規化後に照合）
"""

from typing import Dict, List

# 正規化: 小文字化 + 前後スペース除去 + 内部スペースを_に変換
def normalize_col(col: str) -> str:
    return col.strip().lower().replace(" ", "_").replace("-", "_")


# 共通数値列のエイリアス（各CSV種別で使い回す）
_SESSIONS_ALIASES = ["sessions", "セッション数", "session", "ga:sessions"]
_USERS_ALIASES = ["users", "ユーザー数", "user", "activeusers", "ga:users", "totalusers"]
_NEW_USERS_ALIASES = ["newusers", "新規ユーザー数", "new_users", "new_users", "ga:newusers"]
_PAGEVIEWS_ALIASES = ["screenpageviews", "page_views", "ページビュー数", "pageviews", "ga:pageviews"]
_BOUNCE_RATE_ALIASES = ["bouncerate", "直帰率", "bounce_rate", "ga:bouncerate"]
_AVG_SESSION_DUR_ALIASES = ["averagesessionduration", "平均セッション時間", "avg_session_duration", "ga:avgsessionduration"]
_CONVERSIONS_ALIASES = ["conversions", "コンバージョン数", "goalcompletionsall", "ga:goalcompletionsall"]
_CONVERSION_RATE_ALIASES = ["sessionconversionrate", "コンバージョン率", "conversion_rate", "ga:goalconversionratealll"]
_REVENUE_ALIASES = ["totalrevenue", "収益", "revenue", "ga:transactionrevenue"]


SUMMARY_COLUMN_MAP: Dict[str, List[str]] = {
    "date": ["date", "日付", "ga:date"],
    "sessions": _SESSIONS_ALIASES,
    "users": _USERS_ALIASES,
    "new_users": _NEW_USERS_ALIASES,
    "pageviews": _PAGEVIEWS_ALIASES,
    "bounce_rate": _BOUNCE_RATE_ALIASES,
    "avg_session_duration_sec": _AVG_SESSION_DUR_ALIASES,
    "conversions": _CONVERSIONS_ALIASES,
    "conversion_rate": _CONVERSION_RATE_ALIASES,
    "revenue": _REVENUE_ALIASES,
}

CHANNELS_COLUMN_MAP: Dict[str, List[str]] = {
    "channel_group": [
        "sessiondefaultchannelgroup", "チャネルグループ", "channel_group",
        "defaultchannelgrouping", "ga:channelgrouping", "channelgroup",
    ],
    "sessions": _SESSIONS_ALIASES,
    "users": _USERS_ALIASES,
    "new_users": _NEW_USERS_ALIASES,
    "bounce_rate": _BOUNCE_RATE_ALIASES,
    "avg_session_duration_sec": _AVG_SESSION_DUR_ALIASES,
    "conversions": _CONVERSIONS_ALIASES,
    "conversion_rate": _CONVERSION_RATE_ALIASES,
    "revenue": _REVENUE_ALIASES,
}

LANDING_PAGES_COLUMN_MAP: Dict[str, List[str]] = {
    "landing_page": [
        "landingpageplusquerystring", "ランディングページ", "landing_page",
        "landingpage", "ga:landingpagepath",
    ],
    "sessions": _SESSIONS_ALIASES,
    "users": _USERS_ALIASES,
    "new_users": _NEW_USERS_ALIASES,
    "bounce_rate": _BOUNCE_RATE_ALIASES,
    "avg_session_duration_sec": _AVG_SESSION_DUR_ALIASES,
    "conversions": _CONVERSIONS_ALIASES,
    "conversion_rate": _CONVERSION_RATE_ALIASES,
    "revenue": _REVENUE_ALIASES,
}

DEVICES_COLUMN_MAP: Dict[str, List[str]] = {
    "device_category": [
        "devicecategory", "デバイスカテゴリ", "device_category",
        "device", "ga:devicecategory",
    ],
    "sessions": _SESSIONS_ALIASES,
    "users": _USERS_ALIASES,
    "new_users": _NEW_USERS_ALIASES,
    "bounce_rate": _BOUNCE_RATE_ALIASES,
    "avg_session_duration_sec": _AVG_SESSION_DUR_ALIASES,
    "conversions": _CONVERSIONS_ALIASES,
    "conversion_rate": _CONVERSION_RATE_ALIASES,
    "revenue": _REVENUE_ALIASES,
}

EVENTS_COLUMN_MAP: Dict[str, List[str]] = {
    "event_name": ["eventname", "イベント名", "event_name", "event", "ga:eventaction"],
    "event_count": ["eventcount", "イベント数", "event_count", "ga:totalevents"],
    "users": _USERS_ALIASES,
    "events_per_user": ["eventspersession", "ユーザーあたりのイベント数", "events_per_user"],
}

CSV_TYPE_MAP = {
    "summary": SUMMARY_COLUMN_MAP,
    "channels": CHANNELS_COLUMN_MAP,
    "landing_pages": LANDING_PAGES_COLUMN_MAP,
    "devices": DEVICES_COLUMN_MAP,
    "events": EVENTS_COLUMN_MAP,
}

REQUIRED_COLUMNS = {
    "summary": ["date", "sessions", "users"],
    "channels": ["channel_group", "sessions", "users"],
    "landing_pages": ["landing_page", "sessions"],
    "devices": ["device_category", "sessions"],
    "events": ["event_name", "event_count"],
}

# 表示用日本語ラベル
CHANNEL_LABELS: Dict[str, str] = {
    "Organic Search": "オーガニック検索",
    "Paid Search": "有料検索（リスティング広告）",
    "Direct": "ダイレクト（直接アクセス）",
    "Referral": "参照サイト",
    "Organic Social": "SNS（自然流入）",
    "Paid Social": "SNS（広告）",
    "Email": "メール",
    "Display": "ディスプレイ広告",
    "Organic Video": "動画（自然流入）",
    "Unassigned": "未分類",
    "(Other)": "その他",
}

DEVICE_LABELS: Dict[str, str] = {
    "mobile": "スマートフォン",
    "desktop": "パソコン",
    "tablet": "タブレット",
}

GA4_STANDARD_EVENT_LABELS: Dict[str, str] = {
    "page_view": "ページ閲覧",
    "session_start": "セッション開始",
    "user_engagement": "ユーザーエンゲージメント",
    "scroll": "スクロール",
    "click": "リンククリック",
    "view_item": "商品閲覧",
    "add_to_cart": "カートに追加",
    "begin_checkout": "チェックアウト開始",
    "purchase": "購入完了",
    "sign_up": "会員登録",
    "login": "ログイン",
    "search": "サイト内検索",
    "share": "シェア",
    "file_download": "ファイルダウンロード",
    "video_start": "動画再生開始",
    "video_complete": "動画視聴完了",
    "form_submit": "フォーム送信",
    "generate_lead": "リード獲得",
}


def build_reverse_map(column_map: Dict[str, List[str]]) -> Dict[str, str]:
    """別名 -> 内部キー の逆引きマップを生成"""
    reverse: Dict[str, str] = {}
    for internal_key, aliases in column_map.items():
        for alias in aliases:
            normalized = normalize_col(alias)
            reverse[normalized] = internal_key
    return reverse
