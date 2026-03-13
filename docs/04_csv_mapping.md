# CSVマッピング仕様

## 基本方針

GA4のエクスポートCSVは、**言語設定・UI変更・エクスポート形式**によって列名が揺れる。
列名の別名マッピング辞書（`csv_mappings.py`）を持ち、正規化して内部キーに統一する。

---

## 1. summary（日別サマリー）

### 内部キー → 許容する列名（別名リスト）

| 内部キー | 必須 | 許容する列名（大文字小文字・スペース無視） |
|---|---|---|
| `date` | ✅ | `date`, `日付`, `Date`, `ga:date` |
| `sessions` | ✅ | `sessions`, `セッション数`, `session`, `ga:sessions` |
| `users` | ✅ | `users`, `ユーザー数`, `user`, `activeUsers`, `ga:users` |
| `new_users` | | `newUsers`, `新規ユーザー数`, `new users`, `ga:newUsers` |
| `pageviews` | | `screenPageViews`, `page views`, `ページビュー数`, `pageviews`, `ga:pageviews` |
| `bounce_rate` | | `bounceRate`, `直帰率`, `bounce rate`, `ga:bounceRate` |
| `avg_session_duration_sec` | | `averageSessionDuration`, `平均セッション時間`, `avg session duration`, `ga:avgSessionDuration` |
| `conversions` | | `conversions`, `コンバージョン数`, `goalCompletionsAll`, `ga:goalCompletionsAll` |
| `conversion_rate` | | `sessionConversionRate`, `コンバージョン率`, `conversion rate` |
| `revenue` | | `totalRevenue`, `収益`, `revenue`, `ga:transactionRevenue` |

### バリデーションルール
- `date` は `YYYY-MM-DD` または `YYYYMMDD` 形式
- 数値列は `%` 除去・カンマ除去後にfloat変換
- `bounce_rate` が `%` 表記（例: `42.5%`）の場合は `0.425` に正規化
- `avg_session_duration_sec` が `MM:SS` 形式の場合は秒に変換

---

## 2. channels（チャネル別）

| 内部キー | 必須 | 許容する列名 |
|---|---|---|
| `channel_group` | ✅ | `sessionDefaultChannelGroup`, `チャネルグループ`, `channel group`, `defaultChannelGrouping`, `ga:channelGrouping` |
| `sessions` | ✅ | （summaryと同様） |
| `users` | ✅ | （summaryと同様） |
| `new_users` | | （summaryと同様） |
| `bounce_rate` | | （summaryと同様） |
| `avg_session_duration_sec` | | （summaryと同様） |
| `conversions` | | （summaryと同様） |
| `conversion_rate` | | （summaryと同様） |
| `revenue` | | （summaryと同様） |

### チャネル名の正規化マッピング
GA4のチャネル名は英語のため、表示用の日本語ラベルマッピングを持つ。
```python
CHANNEL_LABELS = {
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
}
```

---

## 3. landing_pages（ランディングページ別）

| 内部キー | 必須 | 許容する列名 |
|---|---|---|
| `landing_page` | ✅ | `landingPagePlusQueryString`, `ランディングページ`, `landing page`, `landingPage`, `ga:landingPagePath` |
| `sessions` | ✅ | （summaryと同様） |
| `users` | | （summaryと同様） |
| `new_users` | | （summaryと同様） |
| `bounce_rate` | | （summaryと同様） |
| `avg_session_duration_sec` | | （summaryと同様） |
| `conversions` | | （summaryと同様） |
| `conversion_rate` | | （summaryと同様） |
| `revenue` | | （summaryと同様） |

### バリデーションルール
- `landing_page` が空・`(not set)` の行はスキップ
- URLが2000文字超の場合はトリミングしてエラーログ

---

## 4. devices（デバイス別）

| 内部キー | 必須 | 許容する列名 |
|---|---|---|
| `device_category` | ✅ | `deviceCategory`, `デバイスカテゴリ`, `device category`, `device`, `ga:deviceCategory` |
| `sessions` | ✅ | （summaryと同様） |
| `users` | | （summaryと同様） |
| `new_users` | | （summaryと同様） |
| `bounce_rate` | | （summaryと同様） |
| `avg_session_duration_sec` | | （summaryと同様） |
| `conversions` | | （summaryと同様） |
| `conversion_rate` | | （summaryと同様） |
| `revenue` | | （summaryと同様） |

### デバイス名の正規化
```python
DEVICE_LABELS = {
    "mobile":  "スマートフォン",
    "desktop": "パソコン",
    "tablet":  "タブレット",
}
```

---

## 5. events（イベント別）

| 内部キー | 必須 | 許容する列名 |
|---|---|---|
| `event_name` | ✅ | `eventName`, `イベント名`, `event name`, `event`, `ga:eventAction` |
| `event_count` | ✅ | `eventCount`, `イベント数`, `event count`, `ga:totalEvents` |
| `users` | | （summaryと同様） |
| `events_per_user` | | `eventsPerSession`, `ユーザーあたりのイベント数`, `events per user` |

---

## GA4 CSVの前処理（共通）

GA4のエクスポートには先頭に不要行が含まれる場合がある:
```
# GA4 プロパティ: 12345678
# 期間: 2024/01/01 - 2024/01/31
# (空行)
date,sessions,users,...
```

### 前処理ステップ
1. `#` で始まる行をスキップ（ヘッダー行として判定しない）
2. 空行をスキップ
3. 最初の非空・非コメント行をヘッダーとして解析
4. ヘッダー列を正規化: 全小文字化 + 前後スペース除去 + 内部スペースを `_` に変換
5. 別名マッピング辞書で内部キーにマッピング
6. マッピングできなかった列は無視（警告ログ出力）

---

## エラーコード一覧

| エラーコード | 意味 | メッセージ例 |
|---|---|---|
| `MISSING_REQUIRED_COLUMN` | 必須列が見つからない | 「日付」列が見つかりません。GA4からエクスポートしたCSVを使ってください。 |
| `INVALID_DATE_FORMAT` | 日付形式が不正 | 3行目の「日付」の値 "2024/1/1" が正しい日付形式ではありません（例: 2024-01-01） |
| `INVALID_NUMBER` | 数値列に数字以外 | 5行目の「セッション数」に数字以外の値が入っています（値: 'abc'） |
| `NEGATIVE_VALUE` | 数値が負 | 8行目の「ユーザー数」が負の値です（値: -5） |
| `RATE_OUT_OF_RANGE` | 率が0〜1範囲外（%正規化後） | 10行目の「直帰率」が有効な範囲外です（値: 150%） |
| `EMPTY_FILE` | ファイルが空 | アップロードされたCSVにデータが含まれていません。 |
| `TOO_MANY_ROWS` | 行数が上限超過 | CSVの行数が上限（50,000行）を超えています。 |
| `INVALID_CSV_TYPE` | csv_typeと列構成が不一致 | 選択したCSV種別「チャネル別」と、ファイルの内容が一致しません。 |
| `DUPLICATE_DATE` | 日付重複（summaryのみ） | 同じ日付のデータが複数行あります（重複: 2024-01-15）。 |
| `ENCODING_ERROR` | エンコーディング問題 | ファイルの文字コードが読み取れません。UTF-8またはShift-JISで保存してください。 |
