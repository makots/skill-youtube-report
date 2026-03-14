# YouTube Report スキル 利用例

## 基本的な使い方

### チャンネル統計の取得

**ユーザー**: 「このYouTubeチャンネルの情報を見せて: UC_x5XG1OV2P6uZZ5FSM9Ttw」

```bash
cd /path/to/skill-youtube-report && uv run scripts/youtube_report.py channel UC_x5XG1OV2P6uZZ5FSM9Ttw
```

出力例:
```
## YouTube チャンネル統計
### Google for Developers

| 項目 | 値 |
| --- | --- |
| チャンネル ID | UC_x5XG1OV2P6uZZ5FSM9Ttw |
| 登録者数 | 2,500,000 |
| 動画数 | 5,432 |
| 総視聴回数 | 350,000,000 |
| 開設日 | 2007-08-06 |
```

### 人気動画ランキング

**ユーザー**: 「このチャンネルで一番見られている動画トップ10を教えて」

```bash
cd /path/to/skill-youtube-report && uv run scripts/youtube_report.py videos UC_x5XG1OV2P6uZZ5FSM9Ttw --limit 10 --order-by view_count
```

### 動画の詳細統計

**ユーザー**: 「この動画のデータを教えて: dQw4w9WgXcQ」

```bash
cd /path/to/skill-youtube-report && uv run scripts/youtube_report.py video dQw4w9WgXcQ
```

### キーワード検索

**ユーザー**: 「このチャンネルでPythonに関する動画を探して」

```bash
cd /path/to/skill-youtube-report && uv run scripts/youtube_report.py search UC_x5XG1OV2P6uZZ5FSM9Ttw -q "Python"
```

## 分析シナリオ

### シナリオ 1: チャンネル全体の分析

```bash
# まずチャンネル概要を確認
uv run scripts/youtube_report.py channel <CHANNEL_ID>

# 最新動画のパフォーマンス
uv run scripts/youtube_report.py videos <CHANNEL_ID> --limit 10

# 人気動画を確認
uv run scripts/youtube_report.py videos <CHANNEL_ID> --limit 20 --order-by view_count

# エンゲージメントの高い動画
uv run scripts/youtube_report.py videos <CHANNEL_ID> --limit 20 --order-by comment_count
```

### シナリオ 2: CSVエクスポートして外部ツールで分析

```bash
uv run scripts/youtube_report.py videos <CHANNEL_ID> --limit 100 --order-by view_count --format csv
```

### シナリオ 3: 特定テーマの動画パフォーマンス

```bash
# テーマで検索して統計を確認
uv run scripts/youtube_report.py search <CHANNEL_ID> -q "AI" --order viewCount
```
