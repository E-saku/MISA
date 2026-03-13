#!/bin/bash
# Xserver VPS デプロイスクリプト
# 使い方: ./deploy.sh

set -e

echo "=== MISA デプロイ開始 ==="

# .env.prod の存在確認
if [ ! -f ".env.prod" ]; then
  echo "エラー: .env.prod が見つかりません"
  echo ".env.prod.example をコピーして設定してください:"
  echo "  cp .env.prod.example .env.prod && nano .env.prod"
  exit 1
fi

# 最新コードを取得
echo ">>> コードを更新中..."
git pull origin claude/ga4-csv-dashboard-02Qlb

# Dockerイメージをビルド
echo ">>> Dockerイメージをビルド中..."
docker compose -f docker-compose.prod.yml --env-file .env.prod build --no-cache

# コンテナを再起動
echo ">>> コンテナを再起動中..."
docker compose -f docker-compose.prod.yml --env-file .env.prod up -d

# ヘルスチェック
echo ">>> ヘルスチェック中..."
sleep 10
curl -sf http://localhost/api/v1/../health > /dev/null && echo "バックエンド: OK" || echo "バックエンド: エラー"
curl -sf http://localhost/ > /dev/null && echo "フロントエンド: OK" || echo "フロントエンド: エラー"

echo "=== デプロイ完了 ==="
echo "サイト: https://$(grep DOMAIN .env.prod | cut -d= -f2)"
