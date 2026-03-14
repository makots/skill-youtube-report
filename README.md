# YouTube Report Skill for Claude Code

YouTube Data API v3 を使って、チャンネルや動画の統計データを取得・レポート生成する [Claude Code](https://claude.com/claude-code) スキルです。

## 機能

- **チャンネル統計**: 登録者数、動画数、総視聴回数を取得
- **動画一覧**: チャンネルの動画を一覧表示（ソート・件数指定対応）
- **動画詳細**: 特定の動画の詳細な統計データを取得
- **動画検索**: チャンネル内の動画をキーワード検索

## セットアップ

### 前提条件

- [uv](https://docs.astral.sh/uv/getting-started/installation/) がインストール済み
- YouTube Data API v3 の API キーまたは GCP サービスアカウント

### 方法 1: GCP サービスアカウント（推奨）

組織での利用やセキュリティを重視する場合に推奨します。

1. [Google Cloud Console](https://console.cloud.google.com/) で YouTube Data API v3 を有効化
2. **APIs & Services** → **Credentials** → **Create Credentials** → **Service account** を選択
3. サービスアカウント名を入力（例: `youtube-report`）して作成
4. 作成したサービスアカウントの **Keys** タブ → **Add Key** → **Create new key** → **JSON** を選択
5. ダウンロードされた JSON キーファイルを安全な場所に保存
6. 環境変数を設定:

```bash
export GOOGLE_APPLICATION_CREDENTIALS="/path/to/service-account-key.json"
export YOUTUBE_CHANNEL_ID="UC..."  # よく使うチャンネル ID（任意）
```

### 方法 2: API キー

手軽に始めたい場合はこちら。公開データの取得のみ対応。

1. [Google Cloud Console](https://console.cloud.google.com/) で YouTube Data API v3 を有効化
2. **APIs & Services** → **Credentials** → **Create Credentials** → **API key** を選択
3. 生成された API キーをコピー（推奨: キーの制限で YouTube Data API v3 のみ許可）
4. 環境変数を設定:

```bash
export YOUTUBE_API_KEY="AIza..."
export YOUTUBE_CHANNEL_ID="UC..."  # よく使うチャンネル ID（任意）
```

詳細な手順は [references/setup-guide.md](references/setup-guide.md) を参照してください。

## 使い方

Claude Code で以下のようなリクエストをすると、スキルが自動で起動します:

- 「YouTubeチャンネルの統計を見せて」
- 「人気動画トップ10を教えて」
- 「チャンネルの最新動画を一覧して」
- 「この動画の再生回数は？」

### スクリプトの直接実行

```bash
cd /path/to/skill-youtube-report

# チャンネル統計
uv run scripts/youtube_report.py channel <CHANNEL_ID>

# 動画一覧（再生回数順トップ20）
uv run scripts/youtube_report.py videos <CHANNEL_ID> --limit 20 --order-by view_count

# 単一動画の詳細
uv run scripts/youtube_report.py video <VIDEO_ID>

# チャンネル内検索
uv run scripts/youtube_report.py search <CHANNEL_ID> -q "検索ワード"
```

### 出力形式

`--format` オプションで出力形式を変更できます:

- `markdown`（デフォルト）
- `csv`
- `json`

## プロジェクト構成

```
skill-youtube-report/
├── SKILL.md                  # スキル定義ファイル
├── pyproject.toml             # Python プロジェクト設定
├── scripts/
│   └── youtube_report.py      # メインスクリプト
├── examples/
│   └── example-usage.md       # 利用例
└── references/
    ├── setup-guide.md         # セットアップ手順
    └── youtube-api-guide.md   # API リファレンス
```

## API クォータ

YouTube Data API v3 には1日あたり **10,000 ユニット** の制限があります。`search` コマンドは1回 100 ユニットを消費するため、`videos` コマンドの利用を推奨します。

## ライセンス

MIT
