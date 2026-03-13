"""
初期データ投入: 指標辞書
"""

from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select
from app.models.metric_dictionary import MetricDictionary


METRIC_DICTIONARY_DATA = [
    {
        "key": "sessions",
        "label_ja": "セッション数",
        "label_en": "Sessions",
        "description_ja": "サイトへの訪問回数です。1人のユーザーが複数回訪問するとその分カウントされます。30分間操作がない場合、次の操作は新しいセッションとしてカウントされます。",
        "unit": "回",
        "category": "traffic",
    },
    {
        "key": "users",
        "label_ja": "ユーザー数",
        "label_en": "Users",
        "description_ja": "サイトに訪れたユニーク（重複なし）のユーザー数です。同じ人が複数回訪問しても1人としてカウントされます。",
        "unit": "人",
        "category": "traffic",
    },
    {
        "key": "new_users",
        "label_ja": "新規ユーザー数",
        "label_en": "New Users",
        "description_ja": "期間内に初めてサイトを訪れたユーザーの数です。リピーターと新規来訪者のバランスを把握するのに役立ちます。",
        "unit": "人",
        "category": "traffic",
    },
    {
        "key": "pageviews",
        "label_ja": "ページビュー数",
        "label_en": "Pageviews",
        "description_ja": "ページが表示された総回数です。同じユーザーが同じページを何度も見るたびにカウントされます。",
        "unit": "回",
        "category": "engagement",
    },
    {
        "key": "bounce_rate",
        "label_ja": "直帰率",
        "label_en": "Bounce Rate",
        "description_ja": "サイトに訪れて最初のページだけ見て帰ってしまったユーザーの割合です。低いほど良く、通常40〜60%が目安です。高い場合はページの内容や使いやすさの改善が必要なサインです。",
        "unit": "%",
        "category": "engagement",
    },
    {
        "key": "avg_session_duration_sec",
        "label_ja": "平均セッション時間",
        "label_en": "Avg. Session Duration",
        "description_ja": "ユーザーが1回の訪問でサイトに滞在した平均時間（秒）です。長いほどコンテンツへの関心が高いといえます。",
        "unit": "秒",
        "category": "engagement",
    },
    {
        "key": "conversions",
        "label_ja": "コンバージョン数",
        "label_en": "Conversions",
        "description_ja": "問い合わせ・購入・会員登録など、サイトで達成したい目標アクションが完了した回数です。ビジネスの成果を直接示す最重要指標のひとつです。",
        "unit": "件",
        "category": "conversion",
    },
    {
        "key": "conversion_rate",
        "label_ja": "コンバージョン率（CVR）",
        "label_en": "Conversion Rate",
        "description_ja": "サイト訪問者のうち、コンバージョンを達成した人の割合です。「コンバージョン数 ÷ セッション数 × 100」で計算されます。業種によって異なりますが、一般的に1〜3%が目安です。",
        "unit": "%",
        "category": "conversion",
    },
    {
        "key": "revenue",
        "label_ja": "収益",
        "label_en": "Revenue",
        "description_ja": "ECサイトなどでの購入によって得られた売上金額です。GA4のeコマース計測を設定している場合に表示されます。",
        "unit": "円",
        "category": "conversion",
    },
]


async def init_metric_dictionary(db: AsyncSession) -> None:
    """指標辞書データが未登録の場合のみ投入"""
    result = await db.execute(select(MetricDictionary).limit(1))
    if result.scalar_one_or_none():
        return  # 既に存在する場合はスキップ

    for data in METRIC_DICTIONARY_DATA:
        db.add(MetricDictionary(**data))
    await db.commit()
