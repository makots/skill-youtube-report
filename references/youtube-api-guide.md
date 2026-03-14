# YouTube Data API v3 リファレンスガイド

## チャンネル統計で取得できる情報

| フィールド | 説明 |
|---|---|
| `subscriberCount` | チャンネル登録者数（非公開設定の場合あり） |
| `videoCount` | 公開動画数 |
| `viewCount` | チャンネル総視聴回数 |
| `title` | チャンネル名 |
| `description` | チャンネル概要 |
| `publishedAt` | チャンネル開設日 |

## 動画統計で取得できる情報

| フィールド | 説明 |
|---|---|
| `viewCount` | 視聴回数 |
| `likeCount` | 高評価数 |
| `commentCount` | コメント数 |
| `duration` | 再生時間（ISO 8601 形式: PT1H2M3S） |
| `title` | 動画タイトル |
| `publishedAt` | 公開日時 |

## 検索のソートオプション

| 値 | 説明 |
|---|---|
| `date` | 公開日順（最新順） |
| `viewCount` | 視聴回数順 |
| `rating` | 評価順 |
| `relevance` | 関連度順（検索クエリ指定時に有効） |

## 動画一覧のソートオプション

| 値 | 説明 |
|---|---|
| `view_count` | 視聴回数順 |
| `like_count` | 高評価数順 |
| `comment_count` | コメント数順 |
| `published_at` | 公開日順 |

## ISO 8601 再生時間の読み方

| 表記 | 意味 |
|---|---|
| `PT1M30S` | 1分30秒 |
| `PT10M` | 10分 |
| `PT1H2M3S` | 1時間2分3秒 |
| `PT45S` | 45秒 |

## API クォータと最適な使い方

### クォータコスト

| エンドポイント | コスト |
|---|---|
| `channels.list` | 1 ユニット |
| `videos.list` | 1 ユニット |
| `playlistItems.list` | 1 ユニット |
| `search.list` | 100 ユニット |

### クォータ節約のコツ

- **動画一覧の取得**: `search` ではなく `videos`（playlistItems + videos.list）サブコマンドを使用する（2 ユニット vs 100+ ユニット）
- **一括取得**: `videos.list` は最大50件を1リクエストで取得可能
- 1日のクォータ上限: **10,000 ユニット**

## よく使うレポートパターン

### チャンネルのダッシュボード
```bash
# チャンネル概要
youtube_report.py channel <CHANNEL_ID>
# 最新動画10件
youtube_report.py videos <CHANNEL_ID> --limit 10
# 人気動画20件
youtube_report.py videos <CHANNEL_ID> --limit 20 --order-by view_count
```

### 動画パフォーマンス分析
```bash
# 視聴回数トップ
youtube_report.py videos <CHANNEL_ID> --limit 50 --order-by view_count
# 高評価が多い動画
youtube_report.py videos <CHANNEL_ID> --limit 50 --order-by like_count
# エンゲージメントが高い動画
youtube_report.py videos <CHANNEL_ID> --limit 50 --order-by comment_count
```

### コンテンツ検索
```bash
# キーワード検索
youtube_report.py search <CHANNEL_ID> -q "キーワード"
# 人気順で検索
youtube_report.py search <CHANNEL_ID> -q "キーワード" --order viewCount
```

### データエクスポート
```bash
# CSV出力
youtube_report.py videos <CHANNEL_ID> --limit 100 --format csv > videos.csv
# JSON出力
youtube_report.py videos <CHANNEL_ID> --limit 100 --format json > videos.json
```
