# MISA - GA4 CSV ダッシュボード

GA4初心者向けのCSVアップロード型ダッシュボードアプリです。
GA4からエクスポートしたCSVをアップロードするだけで、主要KPI・期間比較・チャネル分析・LP分析・デバイス分析・イベント分析・自動インサイト生成が見られます。

## 技術スタック

- **フロントエンド**: Next.js 15 + TypeScript + Tailwind CSS + Recharts
- **バックエンド**: FastAPI + Python + SQLAlchemy
- **データベース**: PostgreSQL 16
- **認証**: JWT (python-jose)
- **CSV処理**: Pandas + Chardet

## ローカル開発環境の起動

### Docker Compose（推奨）

```bash
docker compose up --build
```

- フロントエンド: http://localhost:3000
- バックエンドAPI: http://localhost:8000
- Swagger UI: http://localhost:8000/docs

### 個別起動

**バックエンド**
```bash
cd backend
python -m venv .venv
source .venv/bin/activate  # Windows: .venv\Scripts\activate
pip install -r requirements.txt
cp .env.example .env       # 環境変数を設定
alembic upgrade head        # DBマイグレーション
uvicorn app.main:app --reload
```

**フロントエンド**
```bash
cd frontend
npm install
cp .env.example .env.local  # 環境変数を設定
npm run dev
```

## ディレクトリ構成

詳細は `docs/01_directory_structure.md` を参照してください。

## 対応CSV種別

| 種別 | 説明 |
|---|---|
| `summary` | 日別サマリー（セッション数・ユーザー数など） |
| `channels` | チャネル別（SEO・広告・SNSなどの流入経路） |
| `landing_pages` | ランディングページ別 |
| `devices` | デバイス別（スマホ・PC・タブレット） |
| `events` | イベント別（クリック・購入など） |

GA4の列名ゆらぎ（日本語・英語・旧UA形式）に自動対応します。
詳細は `docs/04_csv_mapping.md` を参照してください。

## テスト実行

```bash
cd backend
pytest tests/ -v
```

## APIドキュメント

起動後、以下にアクセスしてください:
- Swagger UI: http://localhost:8000/docs
- ReDoc: http://localhost:8000/redoc
