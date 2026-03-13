# 初回実装タスク分解（Phase 1 MVP）

## 優先度定義
- 🔴 P0: MVP必須（これなければ動かない）
- 🟡 P1: MVP重要（あると価値が大きく上がる）
- 🟢 P2: 後回し可（Phase 2以降）

---

## Sprint 1: 基盤構築（1週間）

### バックエンド

| # | タスク | 優先度 | 担当 | 備考 |
|---|---|---|---|---|
| B-01 | Dockerfileとdocker-compose作成 | 🔴 | BE | FastAPI + PostgreSQL + Redis |
| B-02 | FastAPIプロジェクト初期化 | 🔴 | BE | `app/main.py`, CORS設定 |
| B-03 | 環境変数管理（pydantic-settings） | 🔴 | BE | `app/core/config.py` |
| B-04 | SQLAlchemy + Alembic設定 | 🔴 | BE | `app/db/session.py` |
| B-05 | 初期マイグレーション作成・実行 | 🔴 | BE | 全テーブル定義 |
| B-06 | JWT認証実装（register/login/me） | 🔴 | BE | `app/api/v1/endpoints/auth.py` |
| B-07 | SQLAlchemyモデル定義（全テーブル） | 🔴 | BE | `app/models/` |
| B-08 | Pydanticスキーマ定義 | 🔴 | BE | `app/schemas/` |

### フロントエンド

| # | タスク | 優先度 | 担当 | 備考 |
|---|---|---|---|---|
| F-01 | Next.jsプロジェクト初期化 | 🔴 | FE | TypeScript + Tailwind + App Router |
| F-02 | 共通レイアウト実装 | 🔴 | FE | Header, Sidebar, DashboardLayout |
| F-03 | 認証UI（ログイン・新規登録画面） | 🔴 | FE | |
| F-04 | APIクライアント設定（axios + interceptor） | 🔴 | FE | `src/lib/api.ts` |
| F-05 | Zustand認証ストア | 🔴 | FE | `src/stores/authStore.ts` |
| F-06 | 認証フック（useAuth） | 🔴 | FE | `src/hooks/useAuth.ts` |
| F-07 | ルート保護（middleware.ts） | 🔴 | FE | 未認証リダイレクト |

---

## Sprint 2: プロジェクト管理 + CSVアップロード（1週間）

### バックエンド

| # | タスク | 優先度 | 担当 | 備考 |
|---|---|---|---|---|
| B-09 | プロジェクトCRUD API実装 | 🔴 | BE | POST/GET /projects, GET /projects/{id} |
| B-10 | CSVアップロードエンドポイント | 🔴 | BE | `multipart/form-data` 受け取り |
| B-11 | CSV列名マッピング辞書実装 | 🔴 | BE | `app/utils/csv_mappings.py` |
| B-12 | CSV前処理（コメント行除去・エンコーディング） | 🔴 | BE | `app/services/csv_normalizer.py` |
| B-13 | CSVバリデーション（全5種別） | 🔴 | BE | `app/services/csv_validator.py` |
| B-14 | CSV正規化・指標テーブルへの保存 | 🔴 | BE | `app/services/metrics_service.py` |
| B-15 | アップロードエラーDB保存と返却 | 🔴 | BE | 人間向けエラーメッセージ |
| B-16 | Supabase Storage連携（またはローカルファイル保存） | 🟡 | BE | MVP時はローカルでも可 |

### フロントエンド

| # | タスク | 優先度 | 担当 | 備考 |
|---|---|---|---|---|
| F-08 | プロジェクト一覧画面 | 🔴 | FE | 空状態ガイダンス付き |
| F-09 | プロジェクト作成フォーム | 🔴 | FE | |
| F-10 | プロジェクト詳細画面 | 🔴 | FE | アップロード履歴一覧 |
| F-11 | CSVアップロードフォーム（Step UI） | 🔴 | FE | ドラッグ＆ドロップ対応 |
| F-12 | アップロード進捗表示 | 🔴 | FE | ポーリングまたはSSE |
| F-13 | エラー表示（行レベル・わかりやすい文言） | 🔴 | FE | |

---

## Sprint 3: ダッシュボード表示（1週間）

### バックエンド

| # | タスク | 優先度 | 担当 | 備考 |
|---|---|---|---|---|
| B-17 | サマリーダッシュボードAPI | 🔴 | BE | KPI + 前期間比 + 日次トレンド |
| B-18 | 前期間比計算ロジック | 🔴 | BE | `dashboard_service.py` |
| B-19 | チャネル別ダッシュボードAPI | 🔴 | BE | シェア計算含む |
| B-20 | LP別ダッシュボードAPI | 🔴 | BE | ソート・ページネーション |
| B-21 | デバイス別ダッシュボードAPI | 🔴 | BE | シェア計算含む |
| B-22 | イベント別ダッシュボードAPI | 🔴 | BE | |
| B-23 | 指標辞書データ投入・APIの実装 | 🟡 | BE | `init_db.py` に初期データ |

### フロントエンド

| # | タスク | 優先度 | 担当 | 備考 |
|---|---|---|---|---|
| F-14 | KPIカード（前期間比・矢印・色） | 🔴 | FE | `components/ui/KpiCard.tsx` |
| F-15 | 日次トレンドグラフ（Recharts LineChart） | 🔴 | FE | |
| F-16 | 期間選択UI（DateRangePicker） | 🔴 | FE | |
| F-17 | チャネル別グラフ・テーブル | 🔴 | FE | |
| F-18 | LP別テーブル（ソート・ページネーション） | 🔴 | FE | |
| F-19 | デバイス別ドーナツグラフ・テーブル | 🔴 | FE | |
| F-20 | イベント別テーブル | 🔴 | FE | |
| F-21 | 指標辞書モーダル | 🟡 | FE | `[?]`ボタン連携 |

---

## Sprint 4: インサイト生成（3〜4日）

### バックエンド

| # | タスク | 優先度 | 担当 | 備考 |
|---|---|---|---|---|
| B-24 | ルールベースインサイトエンジン | 🔴 | BE | `insight_service.py` |
| B-25 | インサイト: KPIトレンド判定 | 🔴 | BE | 前期間比 ±20% 超えを検知 |
| B-26 | インサイト: チャネル機会検知 | 🟡 | BE | CV率が高いが流入少ないチャネル |
| B-27 | インサイト: LP直帰率ワースト | 🟡 | BE | 直帰率60%以上かつセッション100以上 |
| B-28 | インサイト: デバイスCV率差 | 🟡 | BE | モバイルとPCのCV率差が大きい |
| B-29 | インサイト: 重要イベント異常検知 | 🟢 | BE | purchase等が前期間比-30%以下 |
| B-30 | インサイトAPI実装 | 🔴 | BE | フィルタ・dismiss対応 |
| B-31 | アップロード完了時にインサイト自動生成 | 🔴 | BE | upload完了のコールバック |

### フロントエンド

| # | タスク | 優先度 | 担当 | 備考 |
|---|---|---|---|---|
| F-22 | インサイトバナー（ダッシュボード上部） | 🔴 | FE | severity別の色分け |
| F-23 | インサイト非表示（dismiss）機能 | 🟡 | FE | |

---

## Sprint 5: 品質・テスト・デプロイ準備（1週間）

| # | タスク | 優先度 | 担当 | 備考 |
|---|---|---|---|---|
| Q-01 | CSVバリデーターのユニットテスト | 🔴 | BE | pytest |
| Q-02 | CSV正規化のユニットテスト | 🔴 | BE | 各種ゆらぎパターン |
| Q-03 | インサイトサービスのユニットテスト | 🔴 | BE | |
| Q-04 | APIの統合テスト | 🟡 | BE | TestClient使用 |
| Q-05 | フロントエンドの型定義整備 | 🟡 | FE | |
| Q-06 | エラーバウンダリ実装 | 🟡 | FE | |
| Q-07 | レスポンシブデザイン調整 | 🟡 | FE | スマホでも最低限見える |
| Q-08 | ローディング・スケルトン実装 | 🟡 | FE | |
| Q-09 | 環境変数・シークレット整備 | 🔴 | Infra | |
| Q-10 | README・開発手順書 | 🟡 | All | |

---

## インサイトルール一覧（Phase 1 ルールベース）

```python
INSIGHT_RULES = [
    {
        "type": "kpi_trend",
        "condition": "sessions 前期比変化率 >= 0.2",
        "severity": "info",
        "title": "セッション数が先月より {change_rate:.0%} 増加しています",
        "body": "Webサイトへの訪問が増えています。どのチャネルからの流入が増えているか確認しましょう。"
    },
    {
        "type": "kpi_trend",
        "condition": "sessions 前期比変化率 <= -0.2",
        "severity": "warning",
        "title": "セッション数が先月より {change_rate:.0%} 減少しています",
        "body": "訪問者が減っています。広告や検索順位に変化がなかったか確認してください。"
    },
    {
        "type": "lp_underperform",
        "condition": "bounce_rate >= 0.6 AND sessions >= 100",
        "severity": "warning",
        "title": "{landing_page} の直帰率が高すぎます（{bounce_rate:.0%}）",
        "body": "このページを最初に見た訪問者の {bounce_rate:.0%} がすぐに帰ってしまっています。ページの内容や読み込み速度を改善してください。"
    },
    {
        "type": "device_gap",
        "condition": "mobile CV率 < desktop CV率 * 0.5",
        "severity": "warning",
        "title": "スマートフォンからのコンバージョン率がパソコンの半分以下です",
        "body": "スマートフォンユーザーがコンバージョンしにくい状態です。モバイル対応を見直してください。"
    },
    {
        "type": "channel_opportunity",
        "condition": "channel CV率 >= 全体平均CV率 * 1.5 AND channel sessions_share <= 0.1",
        "severity": "info",
        "title": "{channel} はCV率が高いのに流入が少ない状態です",
        "body": "このチャネルに投資すると効率的にコンバージョンを増やせる可能性があります。"
    },
]
```

---

## 依存関係・技術選定

### バックエンド依存

```txt
fastapi==0.115.0
uvicorn[standard]==0.30.0
sqlalchemy==2.0.0
alembic==1.13.0
asyncpg==0.29.0
pydantic==2.7.0
pydantic-settings==2.3.0
python-jose[cryptography]==3.3.0
passlib[bcrypt]==1.7.4
python-multipart==0.0.9
pandas==2.2.0
chardet==5.2.0
pytest==8.2.0
pytest-asyncio==0.23.0
httpx==0.27.0
```

### フロントエンド依存

```json
{
  "next": "15.x",
  "react": "19.x",
  "typescript": "5.x",
  "tailwindcss": "4.x",
  "recharts": "2.x",
  "axios": "1.x",
  "zustand": "5.x",
  "react-dropzone": "14.x",
  "react-hook-form": "7.x",
  "zod": "3.x",
  "date-fns": "3.x",
  "clsx": "2.x"
}
```
