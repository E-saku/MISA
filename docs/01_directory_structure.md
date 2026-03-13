# ディレクトリ構成

```
MISA/
├── docs/                              # 設計ドキュメント
│   ├── 01_directory_structure.md
│   ├── 02_db_schema.md
│   ├── 03_api_definition.md
│   ├── 04_csv_mapping.md
│   ├── 05_screens.md
│   └── 06_task_breakdown.md
│
├── backend/                           # FastAPI バックエンド
│   ├── app/
│   │   ├── __init__.py
│   │   ├── main.py                    # FastAPIアプリエントリポイント
│   │   ├── api/
│   │   │   └── v1/
│   │   │       ├── __init__.py
│   │   │       ├── router.py          # ルーター集約
│   │   │       └── endpoints/
│   │   │           ├── auth.py        # 認証エンドポイント
│   │   │           ├── projects.py    # プロジェクト管理
│   │   │           ├── uploads.py     # CSVアップロード
│   │   │           ├── dashboard.py   # ダッシュボードデータ取得
│   │   │           └── insights.py    # インサイト取得
│   │   ├── core/
│   │   │   ├── config.py              # 環境変数・設定
│   │   │   ├── security.py            # JWT・パスワードハッシュ
│   │   │   └── dependencies.py        # 共通依存性（認証チェック等）
│   │   ├── db/
│   │   │   ├── base.py                # SQLAlchemy Baseクラス
│   │   │   ├── session.py             # DBセッション管理
│   │   │   └── init_db.py             # 初期データ投入
│   │   ├── models/                    # SQLAlchemyモデル（テーブル定義）
│   │   │   ├── user.py
│   │   │   ├── project.py
│   │   │   ├── upload.py
│   │   │   ├── metrics.py             # summary/channel/lp/device/event metrics
│   │   │   ├── insight.py
│   │   │   └── metric_dictionary.py
│   │   ├── schemas/                   # Pydanticスキーマ（リクエスト・レスポンス）
│   │   │   ├── auth.py
│   │   │   ├── project.py
│   │   │   ├── upload.py
│   │   │   ├── dashboard.py
│   │   │   └── insight.py
│   │   ├── services/                  # ビジネスロジック
│   │   │   ├── auth_service.py
│   │   │   ├── project_service.py
│   │   │   ├── upload_service.py      # CSV受け取り・バリデーション・正規化
│   │   │   ├── csv_validator.py       # CSVバリデーション
│   │   │   ├── csv_normalizer.py      # CSV正規化・列名マッピング
│   │   │   ├── metrics_service.py     # 指標計算・保存
│   │   │   ├── dashboard_service.py   # ダッシュボードデータ集計
│   │   │   └── insight_service.py     # ルールベースインサイト生成
│   │   └── utils/
│   │       ├── csv_mappings.py        # CSV列名別名マッピング辞書
│   │       └── date_utils.py          # 日付ユーティリティ
│   ├── tests/
│   │   ├── conftest.py
│   │   ├── unit/
│   │   │   ├── test_csv_validator.py
│   │   │   ├── test_csv_normalizer.py
│   │   │   └── test_insight_service.py
│   │   └── integration/
│   │       ├── test_projects_api.py
│   │       ├── test_uploads_api.py
│   │       └── test_dashboard_api.py
│   ├── alembic/
│   │   ├── env.py
│   │   ├── script.py.mako
│   │   └── versions/
│   │       └── 001_initial_schema.py
│   ├── alembic.ini
│   ├── pyproject.toml
│   ├── requirements.txt
│   ├── Dockerfile
│   └── .env.example
│
├── frontend/                          # Next.js フロントエンド
│   ├── src/
│   │   ├── app/                       # App Router
│   │   │   ├── layout.tsx             # ルートレイアウト
│   │   │   ├── page.tsx               # トップページ（プロジェクト一覧へリダイレクト）
│   │   │   ├── auth/
│   │   │   │   ├── login/page.tsx     # ログイン画面
│   │   │   │   └── register/page.tsx  # 新規登録画面
│   │   │   ├── projects/
│   │   │   │   ├── page.tsx           # プロジェクト一覧
│   │   │   │   ├── new/page.tsx       # プロジェクト作成
│   │   │   │   └── [id]/
│   │   │   │       └── page.tsx       # プロジェクト詳細
│   │   │   ├── upload/
│   │   │   │   └── [projectId]/
│   │   │   │       └── page.tsx       # CSVアップロード画面
│   │   │   └── dashboard/
│   │   │       └── [projectId]/
│   │   │           ├── page.tsx           # ダッシュボード（サマリー）
│   │   │           ├── channels/page.tsx  # チャネル分析
│   │   │           ├── landing-pages/page.tsx # LP分析
│   │   │           ├── devices/page.tsx   # デバイス分析
│   │   │           └── events/page.tsx    # イベント分析
│   │   ├── components/
│   │   │   ├── ui/                    # 汎用UIコンポーネント
│   │   │   │   ├── Button.tsx
│   │   │   │   ├── Card.tsx
│   │   │   │   ├── Badge.tsx
│   │   │   │   ├── Table.tsx
│   │   │   │   ├── Modal.tsx
│   │   │   │   ├── Alert.tsx
│   │   │   │   ├── Spinner.tsx
│   │   │   │   └── Tooltip.tsx
│   │   │   ├── charts/                # Rechartsラッパー
│   │   │   │   ├── LineChart.tsx
│   │   │   │   ├── BarChart.tsx
│   │   │   │   ├── PieChart.tsx
│   │   │   │   └── AreaChart.tsx
│   │   │   ├── layout/
│   │   │   │   ├── Header.tsx
│   │   │   │   ├── Sidebar.tsx
│   │   │   │   ├── DashboardLayout.tsx
│   │   │   │   └── PageTitle.tsx
│   │   │   └── forms/
│   │   │       ├── CsvUploadForm.tsx  # CSVアップロードフォーム
│   │   │       ├── ProjectForm.tsx
│   │   │       └── LoginForm.tsx
│   │   ├── hooks/
│   │   │   ├── useAuth.ts
│   │   │   ├── useDashboard.ts
│   │   │   └── useUpload.ts
│   │   ├── lib/
│   │   │   ├── api.ts                 # APIクライアント（axios）
│   │   │   └── auth.ts                # 認証ユーティリティ
│   │   ├── types/
│   │   │   ├── auth.ts
│   │   │   ├── project.ts
│   │   │   ├── dashboard.ts
│   │   │   └── upload.ts
│   │   └── stores/
│   │       └── authStore.ts           # Zustand認証ストア
│   ├── public/
│   ├── package.json
│   ├── tsconfig.json
│   ├── tailwind.config.ts
│   ├── next.config.ts
│   ├── Dockerfile
│   └── .env.example
│
├── docker-compose.yml                 # 開発環境一括起動
├── docker-compose.prod.yml
├── .env.example
└── README.md
```
