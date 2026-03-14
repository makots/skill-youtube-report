---
name: youtube-report
description: >
  YouTube チャンネルや動画の統計データを取得してレポートを生成する。
  「YouTubeレポート」「チャンネル登録者数」「動画の視聴回数」「YouTube統計」
  「再生回数」「高評価数」「YouTube分析」「動画ランキング」などのキーワードで起動。
---

# YouTube Report スキル

YouTube Data API v3 経由でチャンネル・動画の統計データを取得し、レポートとして表示するスキル。

## 前提条件

このスキルを使用するには、以下のいずれかの認証が必要:

1. **YouTube Data API キー** を環境変数 `YOUTUBE_API_KEY` に設定（推奨・簡単）
2. **GCP サービスアカウント** の JSON キーファイルを `GOOGLE_APPLICATION_CREDENTIALS` に設定

セットアップ手順の詳細は `references/setup-guide.md` を参照。

また、**uv** がインストールされていること。

## スクリプトの実行方法

**重要**: スクリプトの実行には必ず `uv run` を使用する。このスキルのルートディレクトリに `cd` してから実行する。

```bash
cd <このスキルのディレクトリパス> && uv run scripts/youtube_report.py [認証オプション] <サブコマンド> [オプション]
```

### サブコマンド一覧

| サブコマンド | 説明 | 必須引数 |
|---|---|---|
| `channel` | チャンネル統計を取得 | `<channel_id>` |
| `videos` | 動画一覧と統計を取得 | `<channel_id>` |
| `video` | 単一動画の統計を取得 | `<video_id>` |
| `search` | チャンネル内動画を検索 | `<channel_id>` |

### 共通オプション

| オプション | 説明 | デフォルト |
|---|---|---|
| `--api-key` | YouTube Data API キー | `YOUTUBE_API_KEY` 環境変数 |
| `--credentials` | サービスアカウント JSON パス | `GOOGLE_APPLICATION_CREDENTIALS` 環境変数 |
| `--format` | 出力形式（markdown/csv/json） | `markdown` |

### videos サブコマンドのオプション

| オプション | 説明 | デフォルト |
|---|---|---|
| `--limit` | 取得件数 | `25` |
| `--order-by` | ソート対象（view_count/like_count/comment_count/published_at） | なし |
| `--asc` | 昇順ソート | 降順 |

### search サブコマンドのオプション

| オプション | 説明 | デフォルト |
|---|---|---|
| `--query` / `-q` | 検索クエリ | なし |
| `--order` | ソート順（date/viewCount/rating/relevance） | `date` |
| `--limit` | 取得件数 | `25` |

## ユーザーのリクエストに応じた実行例

### 「チャンネルの概要を見せて」
```bash
uv run scripts/youtube_report.py channel <CHANNEL_ID>
```

### 「最新動画の統計」
```bash
uv run scripts/youtube_report.py videos <CHANNEL_ID> --limit 10
```

### 「人気動画トップ20」
```bash
uv run scripts/youtube_report.py videos <CHANNEL_ID> --limit 20 --order-by view_count
```

### 「特定の動画の詳細」
```bash
uv run scripts/youtube_report.py video <VIDEO_ID>
```

### 「チャンネル内で○○に関する動画を検索」
```bash
uv run scripts/youtube_report.py search <CHANNEL_ID> -q "検索ワード"
```

### 「再生回数順で動画を一覧」
```bash
uv run scripts/youtube_report.py search <CHANNEL_ID> --order viewCount --limit 30
```

### 「CSVで動画データをエクスポート」
```bash
uv run scripts/youtube_report.py videos <CHANNEL_ID> --limit 50 --format csv
```

## チャンネル ID の確認方法

ユーザーがチャンネル ID を知らない場合:
- チャンネルの URL から取得: `https://www.youtube.com/channel/<CHANNEL_ID>`
- `@ハンドル名` の場合はチャンネルページのソースから確認が必要
- 環境変数 `YOUTUBE_CHANNEL_ID` が設定されていればそれを使用する

## レスポンスの方針

- レポート結果を取得したら、データの要約・傾向・注目ポイントを簡潔に説明する
- 視聴回数、高評価率、コメント数などの指標から動画のパフォーマンスを分析する
- ユーザーが追加の分析を求めた場合は、適切なサブコマンド・オプションで再実行する
- エラーが発生した場合は `references/setup-guide.md` のトラブルシューティングを参照して案内する

## リファレンス

- セットアップ手順: `references/setup-guide.md`
- API リファレンス: `references/youtube-api-guide.md`
- 利用例: `examples/example-usage.md`
