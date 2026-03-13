# API定義

ベースURL: `/api/v1`
認証: `Authorization: Bearer <JWT>`（全エンドポイント。認証系のみ不要）

---

## 認証

### POST /auth/register
新規ユーザー登録

**Request**
```json
{
  "email": "user@example.com",
  "name": "田中 太郎",
  "password": "strongpassword123"
}
```

**Response 201**
```json
{
  "id": "uuid",
  "email": "user@example.com",
  "name": "田中 太郎"
}
```

---

### POST /auth/login
ログイン（JWTトークン取得）

**Request**
```json
{
  "email": "user@example.com",
  "password": "strongpassword123"
}
```

**Response 200**
```json
{
  "access_token": "eyJ...",
  "token_type": "bearer",
  "expires_in": 3600
}
```

---

### GET /auth/me
ログイン中ユーザー情報

**Response 200**
```json
{
  "id": "uuid",
  "email": "user@example.com",
  "name": "田中 太郎"
}
```

---

## プロジェクト管理

### POST /projects
プロジェクト作成

**Request**
```json
{
  "name": "コーポレートサイト 2024",
  "description": "コーポレートサイトのGA4分析",
  "ga4_property_id": "12345678"
}
```

**Response 201**
```json
{
  "id": "uuid",
  "name": "コーポレートサイト 2024",
  "description": "コーポレートサイトのGA4分析",
  "ga4_property_id": "12345678",
  "created_at": "2024-01-01T00:00:00Z"
}
```

---

### GET /projects
プロジェクト一覧取得

**Response 200**
```json
{
  "items": [
    {
      "id": "uuid",
      "name": "コーポレートサイト 2024",
      "description": "...",
      "upload_count": 5,
      "last_uploaded_at": "2024-01-15T10:00:00Z",
      "created_at": "2024-01-01T00:00:00Z"
    }
  ],
  "total": 1
}
```

---

### GET /projects/{project_id}
プロジェクト詳細

**Response 200**
```json
{
  "id": "uuid",
  "name": "コーポレートサイト 2024",
  "description": "...",
  "ga4_property_id": "12345678",
  "uploads": [
    {
      "id": "uuid",
      "csv_type": "summary",
      "filename": "ga4_summary_2024.csv",
      "status": "success",
      "period_start": "2024-01-01",
      "period_end": "2024-01-31",
      "row_count": 31,
      "created_at": "2024-01-15T10:00:00Z"
    }
  ],
  "created_at": "2024-01-01T00:00:00Z"
}
```

---

## CSVアップロード

### POST /projects/{project_id}/uploads
CSVファイルのアップロード（multipart/form-data）

**Request** (multipart/form-data)
```
file:      <CSVファイル>
csv_type:  summary | channels | landing_pages | devices | events
```

**Response 202** (処理受付)
```json
{
  "upload_id": "uuid",
  "status": "processing",
  "message": "CSVを解析中です。しばらくお待ちください。"
}
```

**Response 422** (バリデーションエラー)
```json
{
  "status": "error",
  "message": "CSVの形式に問題があります。以下を確認してください。",
  "errors": [
    {
      "row": 5,
      "column": "セッション数",
      "error_code": "INVALID_NUMBER",
      "message": "5行目の「セッション数」に数字以外の値が入っています（値: 'abc'）"
    },
    {
      "row": null,
      "column": "date",
      "error_code": "MISSING_REQUIRED_COLUMN",
      "message": "「日付」列が見つかりません。GA4からエクスポートしたCSVを使ってください。"
    }
  ]
}
```

---

### GET /projects/{project_id}/uploads/{upload_id}
アップロード処理状況確認

**Response 200**
```json
{
  "id": "uuid",
  "status": "success",
  "csv_type": "summary",
  "filename": "ga4_summary.csv",
  "period_start": "2024-01-01",
  "period_end": "2024-01-31",
  "row_count": 31,
  "errors": []
}
```

---

## ダッシュボード

### GET /projects/{project_id}/dashboard/summary
サマリーKPI・日次トレンド

**Query Parameters**
```
period_start: YYYY-MM-DD (必須)
period_end:   YYYY-MM-DD (必須)
compare:      true | false (前期間比較、デフォルト: true)
```

**Response 200**
```json
{
  "period": {
    "start": "2024-01-01",
    "end": "2024-01-31"
  },
  "kpis": {
    "sessions": {
      "value": 12500,
      "prev_value": 10200,
      "change_rate": 0.2255,
      "trend": "up"
    },
    "users": {
      "value": 9800,
      "prev_value": 8500,
      "change_rate": 0.1529,
      "trend": "up"
    },
    "new_users": {
      "value": 6200,
      "prev_value": 5100,
      "change_rate": 0.2157,
      "trend": "up"
    },
    "bounce_rate": {
      "value": 0.412,
      "prev_value": 0.455,
      "change_rate": -0.0945,
      "trend": "down_good"
    },
    "avg_session_duration_sec": {
      "value": 182.5,
      "prev_value": 165.0,
      "change_rate": 0.1061,
      "trend": "up"
    },
    "conversions": {
      "value": 325,
      "prev_value": 280,
      "change_rate": 0.1607,
      "trend": "up"
    },
    "conversion_rate": {
      "value": 0.026,
      "prev_value": 0.0275,
      "change_rate": -0.0545,
      "trend": "down_bad"
    }
  },
  "daily_trend": [
    {
      "date": "2024-01-01",
      "sessions": 380,
      "users": 310,
      "conversions": 10
    }
  ]
}
```

---

### GET /projects/{project_id}/dashboard/channels
チャネル別指標

**Query Parameters**
```
period_start: YYYY-MM-DD
period_end:   YYYY-MM-DD
```

**Response 200**
```json
{
  "period": { "start": "2024-01-01", "end": "2024-01-31" },
  "channels": [
    {
      "channel_group": "Organic Search",
      "sessions": 5200,
      "users": 4100,
      "bounce_rate": 0.38,
      "avg_session_duration_sec": 210.5,
      "conversions": 145,
      "conversion_rate": 0.0279,
      "revenue": 145000.00,
      "sessions_share": 0.416
    }
  ]
}
```

---

### GET /projects/{project_id}/dashboard/landing-pages
ランディングページ別指標

**Query Parameters**
```
period_start: YYYY-MM-DD
period_end:   YYYY-MM-DD
limit:        integer (デフォルト: 20)
sort_by:      sessions | conversions | bounce_rate (デフォルト: sessions)
```

**Response 200**
```json
{
  "period": { "start": "2024-01-01", "end": "2024-01-31" },
  "landing_pages": [
    {
      "landing_page": "/",
      "sessions": 3200,
      "users": 2800,
      "bounce_rate": 0.52,
      "avg_session_duration_sec": 95.0,
      "conversions": 32,
      "conversion_rate": 0.01
    }
  ],
  "total": 150
}
```

---

### GET /projects/{project_id}/dashboard/devices
デバイス別指標

**Response 200**
```json
{
  "period": { "start": "2024-01-01", "end": "2024-01-31" },
  "devices": [
    {
      "device_category": "mobile",
      "device_label": "スマートフォン",
      "sessions": 7500,
      "users": 6100,
      "bounce_rate": 0.48,
      "avg_session_duration_sec": 145.0,
      "conversions": 150,
      "conversion_rate": 0.02,
      "sessions_share": 0.60
    }
  ]
}
```

---

### GET /projects/{project_id}/dashboard/events
イベント別指標

**Query Parameters**
```
period_start: YYYY-MM-DD
period_end:   YYYY-MM-DD
limit:        integer (デフォルト: 30)
sort_by:      event_count | users (デフォルト: event_count)
```

**Response 200**
```json
{
  "period": { "start": "2024-01-01", "end": "2024-01-31" },
  "events": [
    {
      "event_name": "page_view",
      "event_label": "ページ閲覧",
      "event_count": 45000,
      "users": 9800,
      "events_per_user": 4.59
    }
  ]
}
```

---

## インサイト

### GET /projects/{project_id}/insights
自動生成インサイト一覧

**Query Parameters**
```
period_start:  YYYY-MM-DD
period_end:    YYYY-MM-DD
severity:      info | warning | critical
dismissed:     false (デフォルト: false)
```

**Response 200**
```json
{
  "insights": [
    {
      "id": "uuid",
      "insight_type": "channel_opportunity",
      "severity": "warning",
      "title": "オーガニック検索からの流入が先月比 +22% 増加しています",
      "body": "SEO施策の効果が出ている可能性があります。引き続きコンテンツ強化を続けましょう。",
      "metric_key": "organic_sessions",
      "metric_value": 5200,
      "period_start": "2024-01-01",
      "period_end": "2024-01-31",
      "created_at": "2024-01-31T23:00:00Z"
    }
  ],
  "total": 5
}
```

---

### PATCH /projects/{project_id}/insights/{insight_id}/dismiss
インサイトを非表示にする

**Response 200**
```json
{ "id": "uuid", "is_dismissed": true }
```

---

## 指標辞書

### GET /metric-dictionary
指標の説明一覧

**Response 200**
```json
{
  "metrics": [
    {
      "key": "sessions",
      "label_ja": "セッション数",
      "label_en": "Sessions",
      "description_ja": "サイトへの訪問回数です。1人のユーザーが複数回訪問するとその分カウントされます。",
      "unit": "回",
      "category": "traffic"
    }
  ]
}
```

---

## エラーレスポンス共通形式

```json
{
  "detail": {
    "code": "ERROR_CODE",
    "message": "人間向けエラーメッセージ"
  }
}
```

| HTTPステータス | 意味 |
|---|---|
| 400 | リクエスト不正 |
| 401 | 未認証 |
| 403 | アクセス権限なし |
| 404 | リソースが見つからない |
| 422 | バリデーションエラー |
| 500 | サーバーエラー |
