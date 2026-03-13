# DBスキーマ定義

## ER図概要

```
users ──< projects ──< uploads ──< upload_errors
                  └──< daily_summary_metrics
                  └──< channel_metrics
                  └──< landing_page_metrics
                  └──< device_metrics
                  └──< event_metrics
                  └──< insights

metric_dictionary  (独立マスターテーブル)
```

---

## テーブル定義

### users
```sql
CREATE TABLE users (
    id          UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    email       VARCHAR(255) UNIQUE NOT NULL,
    name        VARCHAR(100) NOT NULL,
    hashed_password VARCHAR(255) NOT NULL,
    is_active   BOOLEAN NOT NULL DEFAULT TRUE,
    created_at  TIMESTAMPTZ NOT NULL DEFAULT NOW(),
    updated_at  TIMESTAMPTZ NOT NULL DEFAULT NOW()
);
```

### projects
```sql
CREATE TABLE projects (
    id          UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    user_id     UUID NOT NULL REFERENCES users(id) ON DELETE CASCADE,
    name        VARCHAR(200) NOT NULL,
    description TEXT,
    ga4_property_id VARCHAR(50),   -- GA4プロパティID（任意）
    created_at  TIMESTAMPTZ NOT NULL DEFAULT NOW(),
    updated_at  TIMESTAMPTZ NOT NULL DEFAULT NOW()
);
CREATE INDEX idx_projects_user_id ON projects(user_id);
```

### uploads
```sql
CREATE TABLE uploads (
    id            UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    project_id    UUID NOT NULL REFERENCES projects(id) ON DELETE CASCADE,
    csv_type      VARCHAR(20) NOT NULL CHECK (csv_type IN ('summary','channels','landing_pages','devices','events')),
    filename      VARCHAR(500) NOT NULL,
    storage_path  VARCHAR(1000),          -- Supabase/S3パス
    status        VARCHAR(20) NOT NULL DEFAULT 'pending'
                    CHECK (status IN ('pending','processing','success','error')),
    period_start  DATE,                   -- データ期間（CSV内から抽出）
    period_end    DATE,
    row_count     INTEGER,               -- 処理済み行数
    error_message TEXT,                  -- 全体エラー（致命的エラー時）
    uploaded_by   UUID NOT NULL REFERENCES users(id),
    created_at    TIMESTAMPTZ NOT NULL DEFAULT NOW(),
    updated_at    TIMESTAMPTZ NOT NULL DEFAULT NOW()
);
CREATE INDEX idx_uploads_project_id ON uploads(project_id);
CREATE INDEX idx_uploads_csv_type   ON uploads(csv_type);
CREATE INDEX idx_uploads_period     ON uploads(period_start, period_end);
```

### upload_errors
```sql
CREATE TABLE upload_errors (
    id          UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    upload_id   UUID NOT NULL REFERENCES uploads(id) ON DELETE CASCADE,
    row_number  INTEGER,           -- エラー行番号（NULL=ファイル全体エラー）
    column_name VARCHAR(100),      -- 問題のある列名
    error_code  VARCHAR(50) NOT NULL,
    message     TEXT NOT NULL,     -- 人間向けわかりやすいメッセージ
    raw_value   TEXT,              -- 問題のあった生の値
    created_at  TIMESTAMPTZ NOT NULL DEFAULT NOW()
);
CREATE INDEX idx_upload_errors_upload_id ON upload_errors(upload_id);
```

### daily_summary_metrics
```sql
CREATE TABLE daily_summary_metrics (
    id              UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    project_id      UUID NOT NULL REFERENCES projects(id) ON DELETE CASCADE,
    upload_id       UUID NOT NULL REFERENCES uploads(id) ON DELETE CASCADE,
    date            DATE NOT NULL,
    sessions        INTEGER,
    users           INTEGER,
    new_users       INTEGER,
    pageviews       INTEGER,
    bounce_rate     NUMERIC(5,4),      -- 0.0000〜1.0000
    avg_session_duration_sec NUMERIC(10,2),
    conversions     INTEGER,
    conversion_rate NUMERIC(5,4),
    revenue         NUMERIC(15,2),
    created_at      TIMESTAMPTZ NOT NULL DEFAULT NOW(),
    UNIQUE (project_id, date)
);
CREATE INDEX idx_dsm_project_date ON daily_summary_metrics(project_id, date);
```

### channel_metrics
```sql
CREATE TABLE channel_metrics (
    id              UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    project_id      UUID NOT NULL REFERENCES projects(id) ON DELETE CASCADE,
    upload_id       UUID NOT NULL REFERENCES uploads(id) ON DELETE CASCADE,
    period_start    DATE NOT NULL,
    period_end      DATE NOT NULL,
    channel_group   VARCHAR(100) NOT NULL,   -- Organic Search, Paid Search, etc.
    sessions        INTEGER,
    users           INTEGER,
    new_users       INTEGER,
    bounce_rate     NUMERIC(5,4),
    avg_session_duration_sec NUMERIC(10,2),
    conversions     INTEGER,
    conversion_rate NUMERIC(5,4),
    revenue         NUMERIC(15,2),
    created_at      TIMESTAMPTZ NOT NULL DEFAULT NOW(),
    UNIQUE (project_id, period_start, period_end, channel_group)
);
CREATE INDEX idx_cm_project_period ON channel_metrics(project_id, period_start, period_end);
```

### landing_page_metrics
```sql
CREATE TABLE landing_page_metrics (
    id              UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    project_id      UUID NOT NULL REFERENCES projects(id) ON DELETE CASCADE,
    upload_id       UUID NOT NULL REFERENCES uploads(id) ON DELETE CASCADE,
    period_start    DATE NOT NULL,
    period_end      DATE NOT NULL,
    landing_page    VARCHAR(2000) NOT NULL,
    sessions        INTEGER,
    users           INTEGER,
    new_users       INTEGER,
    bounce_rate     NUMERIC(5,4),
    avg_session_duration_sec NUMERIC(10,2),
    conversions     INTEGER,
    conversion_rate NUMERIC(5,4),
    revenue         NUMERIC(15,2),
    created_at      TIMESTAMPTZ NOT NULL DEFAULT NOW(),
    UNIQUE (project_id, period_start, period_end, landing_page)
);
CREATE INDEX idx_lpm_project_period ON landing_page_metrics(project_id, period_start, period_end);
```

### device_metrics
```sql
CREATE TABLE device_metrics (
    id              UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    project_id      UUID NOT NULL REFERENCES projects(id) ON DELETE CASCADE,
    upload_id       UUID NOT NULL REFERENCES uploads(id) ON DELETE CASCADE,
    period_start    DATE NOT NULL,
    period_end      DATE NOT NULL,
    device_category VARCHAR(50) NOT NULL,  -- mobile / desktop / tablet
    sessions        INTEGER,
    users           INTEGER,
    new_users       INTEGER,
    bounce_rate     NUMERIC(5,4),
    avg_session_duration_sec NUMERIC(10,2),
    conversions     INTEGER,
    conversion_rate NUMERIC(5,4),
    revenue         NUMERIC(15,2),
    created_at      TIMESTAMPTZ NOT NULL DEFAULT NOW(),
    UNIQUE (project_id, period_start, period_end, device_category)
);
CREATE INDEX idx_dm_project_period ON device_metrics(project_id, period_start, period_end);
```

### event_metrics
```sql
CREATE TABLE event_metrics (
    id              UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    project_id      UUID NOT NULL REFERENCES projects(id) ON DELETE CASCADE,
    upload_id       UUID NOT NULL REFERENCES uploads(id) ON DELETE CASCADE,
    period_start    DATE NOT NULL,
    period_end      DATE NOT NULL,
    event_name      VARCHAR(200) NOT NULL,
    event_count     BIGINT,
    users           INTEGER,
    events_per_user NUMERIC(10,2),
    created_at      TIMESTAMPTZ NOT NULL DEFAULT NOW(),
    UNIQUE (project_id, period_start, period_end, event_name)
);
CREATE INDEX idx_em_project_period ON event_metrics(project_id, period_start, period_end);
```

### insights
```sql
CREATE TABLE insights (
    id              UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    project_id      UUID NOT NULL REFERENCES projects(id) ON DELETE CASCADE,
    upload_id       UUID REFERENCES uploads(id) ON DELETE SET NULL,
    insight_type    VARCHAR(50) NOT NULL,
        -- 'kpi_trend' | 'channel_opportunity' | 'lp_underperform'
        -- | 'device_gap' | 'event_anomaly' | 'comparison'
    severity        VARCHAR(10) NOT NULL DEFAULT 'info'
                    CHECK (severity IN ('info','warning','critical')),
    title           VARCHAR(300) NOT NULL,
    body            TEXT NOT NULL,        -- 人間向けわかりやすい説明
    metric_key      VARCHAR(100),         -- 関連指標キー
    metric_value    NUMERIC(20,4),        -- 数値（任意）
    threshold       NUMERIC(20,4),        -- 判定閾値（任意）
    period_start    DATE,
    period_end      DATE,
    is_dismissed    BOOLEAN NOT NULL DEFAULT FALSE,
    created_at      TIMESTAMPTZ NOT NULL DEFAULT NOW()
);
CREATE INDEX idx_insights_project ON insights(project_id, created_at DESC);
```

### metric_dictionary
```sql
CREATE TABLE metric_dictionary (
    id          SERIAL PRIMARY KEY,
    key         VARCHAR(100) UNIQUE NOT NULL,   -- 内部キー名
    label_ja    VARCHAR(200) NOT NULL,           -- 日本語ラベル
    label_en    VARCHAR(200) NOT NULL,           -- 英語ラベル
    description_ja TEXT NOT NULL,               -- 初心者向け説明（日本語）
    unit        VARCHAR(20),                    -- '%', '秒', '回', '円' etc.
    category    VARCHAR(50),                    -- 'engagement','conversion','traffic'
    created_at  TIMESTAMPTZ NOT NULL DEFAULT NOW()
);
```

---

## マイグレーション方針

- Alembic を使用
- `versions/001_initial_schema.py` に全テーブルを一括作成
- 本番は `alembic upgrade head` で適用
- ロールバックは `alembic downgrade -1`
