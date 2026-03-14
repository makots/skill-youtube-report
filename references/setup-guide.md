# YouTube Report セットアップガイド

## 前提条件

- Google Cloud Platform (GCP) アカウント
- `uv` コマンドがインストール済み（[インストール方法](https://docs.astral.sh/uv/getting-started/installation/)）

## 方法 1: API キーを使用する（推奨・簡単）

公開データの取得のみであれば API キーで十分。

### 1. GCP プロジェクトの準備

1. [Google Cloud Console](https://console.cloud.google.com/) にアクセス
2. 新しいプロジェクトを作成（または既存のプロジェクトを選択）
3. **APIs & Services** → **Enable APIs and Services** をクリック
4. 「YouTube Data API v3」を検索して **有効化** する

### 2. API キーの作成

1. **APIs & Services** → **Credentials** に移動
2. **Create Credentials** → **API key** を選択
3. 生成された API キーをコピーする
4. （推奨）**Restrict key** でキーの制限を設定:
   - **API restrictions** → **YouTube Data API v3** のみ許可

### 3. 環境変数の設定

```bash
# ~/.zshrc や ~/.bashrc に追加
export YOUTUBE_API_KEY="AIza..."
export YOUTUBE_CHANNEL_ID="UC..."  # よく使うチャンネル ID（任意）
```

設定後、シェルを再起動するか `source ~/.zshrc` を実行する。

## 方法 2: サービスアカウントを使用する

組織内のプライベートデータにアクセスする場合はサービスアカウントを使用する。

### 1. GCP プロジェクトの準備

方法 1 と同じ手順で YouTube Data API v3 を有効化する。

### 2. サービスアカウントの作成

1. **APIs & Services** → **Credentials** に移動
2. **Create Credentials** → **Service account** を選択
3. サービスアカウント名を入力（例: `youtube-report`）
4. 作成後、サービスアカウントの詳細ページを開く
5. **Keys** タブ → **Add Key** → **Create new key** → **JSON** を選択
6. JSON キーファイルがダウンロードされる → 安全な場所に保存

### 3. 環境変数の設定

```bash
# ~/.zshrc や ~/.bashrc に追加
export GOOGLE_APPLICATION_CREDENTIALS="/path/to/service-account-key.json"
export YOUTUBE_CHANNEL_ID="UC..."  # よく使うチャンネル ID（任意）
```

## 動作確認

```bash
cd /path/to/skill-youtube-report
uv run scripts/youtube_report.py channel <CHANNEL_ID>
```

チャンネルの登録者数・動画数・総視聴回数が表示されれば成功。

## YouTube チャンネル ID の確認方法

### URL から確認

- `https://www.youtube.com/channel/UCxxxxxxxx` → `UCxxxxxxxx` がチャンネル ID
- `https://www.youtube.com/@handle` の場合 → ページソースで `channelId` を検索

### YouTube Studio から確認

1. [YouTube Studio](https://studio.youtube.com/) にアクセス
2. 左メニュー → **設定** → **チャンネル** → **詳細設定**
3. チャンネル ID が表示される

## API クォータについて

YouTube Data API v3 には1日あたり **10,000 ユニット** のクォータ制限がある。

| オペレーション | コスト（ユニット） |
|---|---|
| channels.list | 1 |
| videos.list | 1 |
| playlistItems.list | 1 |
| search.list | 100 |

**注意**: `search` サブコマンドは1回あたり 100 ユニットを消費するため、多用に注意。

## トラブルシューティング

### `API key not valid` エラー
- API キーが正しくコピーされているか確認
- YouTube Data API v3 が GCP プロジェクトで有効化されているか確認
- API キーの制限設定で YouTube Data API v3 が許可されているか確認

### `quotaExceeded` エラー
- 1日のクォータ（10,000 ユニット）を超過した
- 翌日（太平洋時間 0:00）にリセットされる
- `search` コマンドの使用を控えて `videos` コマンドを使用する

### `channelNotFound` / `videoNotFound` エラー
- チャンネル ID・動画 ID が正しいか確認
- チャンネル ID は `UC` で始まる文字列（ハンドル名ではない）
- 動画 ID は URL の `v=` パラメータの値（例: `dQw4w9WgXcQ`）

### 認証エラー（サービスアカウント使用時）
- JSON キーファイルのパスが正しいか確認
- `GOOGLE_APPLICATION_CREDENTIALS` 環境変数が設定されているか確認
