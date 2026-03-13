# Xserver VPS デプロイ手順

## 前提条件

- **Xserver VPS**（共有サーバーは不可。VPSが必要）
- プラン: **2GBメモリ以上**推奨（1GBでも動くが余裕を持って）
- OS: **Ubuntu 22.04 LTS**
- ドメイン取得済み（XserverドメインまたはXdomain）

> ⚠️ Xserverの**共有レンタルサーバー**ではDockerが使えないため動きません。
> **Xserver VPS** または **Xserver Cloud** が必要です。

---

## STEP 1: VPSの初期設定

### SSHでログイン
```bash
ssh root@YOUR_SERVER_IP
```

### Dockerをインストール
```bash
# パッケージ更新
apt update && apt upgrade -y

# Dockerをインストール
curl -fsSL https://get.docker.com | sh

# docker composeプラグインを確認
docker compose version

# 自動起動を有効化
systemctl enable docker
systemctl start docker
```

### ファイアウォール設定
```bash
ufw allow 22    # SSH
ufw allow 80    # HTTP
ufw allow 443   # HTTPS
ufw enable
```

---

## STEP 2: ドメインのDNS設定

Xserverのドメイン管理画面で **Aレコード** を設定：

| ホスト名 | タイプ | 値 |
|---|---|---|
| `@` | A | VPSのIPアドレス |
| `www` | A | VPSのIPアドレス |

DNSの反映には最大24時間かかります。事前に設定しておきましょう。

---

## STEP 3: アプリをVPSに配置

```bash
# VPS上で作業
cd /opt
git clone https://github.com/YOUR_USERNAME/MISA.git
cd MISA
```

---

## STEP 4: 環境変数を設定

```bash
cp .env.prod.example .env.prod
nano .env.prod
```

以下を編集：

```env
DOMAIN=your-domain.com        # 取得したドメインに変更
POSTGRES_PASSWORD=安全なパスワード
SECRET_KEY=$(openssl rand -hex 32)   # ← このコマンドで生成した値
```

`SECRET_KEY`の生成:
```bash
openssl rand -hex 32
# 出力例: a3f8b2c1d4e5f6a7b8c9d0e1f2a3b4c5d6e7f8a9b0c1d2e3f4a5b6c7d8e9f0a1
```

---

## STEP 5: SSL証明書の取得（初回のみ）

### ① まずHTTPのみで起動

```bash
# nginx設定をHTTP専用に切り替え
cp nginx/nginx.http-only.conf nginx/nginx.conf.bak
cp nginx/nginx.http-only.conf nginx/nginx.conf
```

`nginx/nginx.conf` の `YOUR_DOMAIN.com` を実際のドメインに置換:
```bash
sed -i 's/YOUR_DOMAIN.com/your-domain.com/g' nginx/nginx.conf
```

```bash
# 起動（HTTP only）
docker compose -f docker-compose.prod.yml --env-file .env.prod up -d db backend frontend nginx
```

### ② Let's Encrypt で証明書取得

```bash
docker compose -f docker-compose.prod.yml --env-file .env.prod run --rm certbot \
  certonly --webroot \
  --webroot-path=/var/www/certbot \
  --email your-email@example.com \
  --agree-tos \
  --no-eff-email \
  -d your-domain.com \
  -d www.your-domain.com
```

### ③ HTTPS設定に切り替え

```bash
# バックアップから復元（HTTPS版）
cp nginx/nginx.conf.bak nginx/nginx.conf

# ドメイン名を置換
sed -i 's/YOUR_DOMAIN.com/your-domain.com/g' nginx/nginx.conf

# Nginxを再起動
docker compose -f docker-compose.prod.yml --env-file .env.prod restart nginx
```

---

## STEP 6: 全サービスを起動

```bash
docker compose -f docker-compose.prod.yml --env-file .env.prod up -d
```

### 動作確認
```bash
# ログ確認
docker compose -f docker-compose.prod.yml logs -f

# コンテナ状態
docker compose -f docker-compose.prod.yml ps
```

ブラウザで `https://your-domain.com` を開いてログイン画面が表示されれば成功！

---

## STEP 7: 以降のデプロイ（コード更新時）

```bash
cd /opt/MISA
./deploy.sh
```

---

## 運用Tips

### ログ確認
```bash
# バックエンドのログ
docker compose -f docker-compose.prod.yml logs backend -f --tail=100

# Nginxのアクセスログ
docker compose -f docker-compose.prod.yml logs nginx -f
```

### DBバックアップ
```bash
# バックアップ取得
docker compose -f docker-compose.prod.yml exec db \
  pg_dump -U misa_user misa_db > backup_$(date +%Y%m%d).sql

# 復元
docker compose -f docker-compose.prod.yml exec -T db \
  psql -U misa_user misa_db < backup_20240101.sql
```

### SSL証明書の更新確認
証明書は `certbot` コンテナが12時間ごとに自動更新します。手動で確認する場合:
```bash
docker compose -f docker-compose.prod.yml run --rm certbot renew --dry-run
```

### コンテナの再起動
```bash
# 全サービス再起動
docker compose -f docker-compose.prod.yml restart

# DBだけ再起動
docker compose -f docker-compose.prod.yml restart db
```

---

## Xserver VPS 推奨スペック

| 用途 | プラン | 月額目安 |
|---|---|---|
| 個人・小規模 | 2GBプラン | 約830円〜 |
| 中規模（50人以上） | 4GBプラン | 約1,400円〜 |

※ 2024年時点の価格。Xserver公式サイトを確認してください。

---

## トラブルシューティング

### ポート80/443が使えない場合
```bash
# ポートの使用確認
lsof -i :80
lsof -i :443
```

### DBに接続できない場合
```bash
# DBコンテナが起動しているか確認
docker compose -f docker-compose.prod.yml ps db
docker compose -f docker-compose.prod.yml logs db
```

### ビルドエラーが出る場合
```bash
# キャッシュを無効化してビルド
docker compose -f docker-compose.prod.yml build --no-cache
docker system prune -f  # 不要なイメージを削除
```
