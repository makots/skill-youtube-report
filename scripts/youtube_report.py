#!/usr/bin/env python3
"""YouTube Report Generator - YouTube Data API v3 データ取得スクリプト"""

import argparse
import csv
import io
import json
import os
import sys

from google.oauth2 import service_account
from googleapiclient.discovery import build


SCOPES = ["https://www.googleapis.com/auth/youtube.readonly"]


def create_client(credentials_path: str | None = None):
    """YouTube Data API クライアントを作成する。"""
    creds_path = credentials_path or os.environ.get("GOOGLE_APPLICATION_CREDENTIALS")
    if not creds_path:
        print(
            "エラー: 認証情報が指定されていません。\n"
            "--credentials オプションまたは GOOGLE_APPLICATION_CREDENTIALS 環境変数を設定してください。",
            file=sys.stderr,
        )
        sys.exit(1)

    credentials = service_account.Credentials.from_service_account_file(
        creds_path, scopes=SCOPES
    )
    return build("youtube", "v3", credentials=credentials)


def create_client_with_api_key(api_key: str):
    """API キーで YouTube Data API クライアントを作成する。"""
    return build("youtube", "v3", developerKey=api_key)


def get_client(args):
    """引数に応じてクライアントを作成する。"""
    api_key = args.api_key or os.environ.get("YOUTUBE_API_KEY")
    if api_key:
        return create_client_with_api_key(api_key)
    return create_client(args.credentials)


def get_channel_stats(youtube, channel_id: str) -> dict:
    """チャンネルの統計情報を取得する。"""
    response = (
        youtube.channels()
        .list(part="snippet,statistics,contentDetails", id=channel_id)
        .execute()
    )

    if not response.get("items"):
        print(f"エラー: チャンネル '{channel_id}' が見つかりません。", file=sys.stderr)
        sys.exit(1)

    item = response["items"][0]
    snippet = item["snippet"]
    stats = item["statistics"]

    return {
        "channel_id": channel_id,
        "title": snippet["title"],
        "description": snippet.get("description", "")[:200],
        "published_at": snippet["publishedAt"],
        "subscriber_count": stats.get("subscriberCount", "非公開"),
        "video_count": stats.get("videoCount", "0"),
        "view_count": stats.get("viewCount", "0"),
        "uploads_playlist_id": item["contentDetails"]["relatedPlaylists"]["uploads"],
    }


def get_video_list(youtube, playlist_id: str, limit: int = 50) -> list[dict]:
    """プレイリスト（アップロード一覧）から動画リストを取得する。"""
    videos = []
    next_page_token = None

    while len(videos) < limit:
        max_results = min(50, limit - len(videos))
        response = (
            youtube.playlistItems()
            .list(
                part="snippet,contentDetails",
                playlistId=playlist_id,
                maxResults=max_results,
                pageToken=next_page_token,
            )
            .execute()
        )

        for item in response.get("items", []):
            videos.append(
                {
                    "video_id": item["contentDetails"]["videoId"],
                    "title": item["snippet"]["title"],
                    "published_at": item["snippet"]["publishedAt"],
                }
            )

        next_page_token = response.get("nextPageToken")
        if not next_page_token:
            break

    return videos[:limit]


def get_video_stats(youtube, video_ids: list[str]) -> list[dict]:
    """動画の統計情報を一括取得する。"""
    results = []
    # API は最大50件ずつ
    for i in range(0, len(video_ids), 50):
        batch = video_ids[i : i + 50]
        response = (
            youtube.videos()
            .list(part="snippet,statistics,contentDetails", id=",".join(batch))
            .execute()
        )

        for item in response.get("items", []):
            snippet = item["snippet"]
            stats = item["statistics"]
            results.append(
                {
                    "video_id": item["id"],
                    "title": snippet["title"],
                    "published_at": snippet["publishedAt"],
                    "view_count": int(stats.get("viewCount", 0)),
                    "like_count": int(stats.get("likeCount", 0)),
                    "comment_count": int(stats.get("commentCount", 0)),
                    "duration": item["contentDetails"]["duration"],
                }
            )

    return results


def get_video_stats_by_id(youtube, video_id: str) -> dict:
    """単一動画の統計情報を取得する。"""
    results = get_video_stats(youtube, [video_id])
    if not results:
        print(f"エラー: 動画 '{video_id}' が見つかりません。", file=sys.stderr)
        sys.exit(1)
    return results[0]


def search_videos(
    youtube,
    channel_id: str,
    query: str | None = None,
    order: str = "date",
    limit: int = 25,
) -> list[dict]:
    """チャンネル内の動画を検索する。"""
    params = {
        "part": "snippet",
        "channelId": channel_id,
        "type": "video",
        "order": order,
        "maxResults": min(limit, 50),
    }
    if query:
        params["q"] = query

    response = youtube.search().list(**params).execute()

    videos = []
    for item in response.get("items", []):
        videos.append(
            {
                "video_id": item["id"]["videoId"],
                "title": item["snippet"]["title"],
                "published_at": item["snippet"]["publishedAt"],
                "description": item["snippet"]["description"][:100],
            }
        )

    return videos


# --- サブコマンド実行関数 ---


def cmd_channel(youtube, args) -> dict:
    """チャンネル統計を取得する。"""
    stats = get_channel_stats(youtube, args.channel_id)
    return {
        "type": "channel",
        "data": stats,
    }


def cmd_videos(youtube, args) -> dict:
    """動画一覧と統計を取得する。"""
    channel_stats = get_channel_stats(youtube, args.channel_id)
    playlist_id = channel_stats["uploads_playlist_id"]

    video_list = get_video_list(youtube, playlist_id, limit=args.limit)
    video_ids = [v["video_id"] for v in video_list]

    video_stats = get_video_stats(youtube, video_ids)

    if args.order_by:
        reverse = not args.asc
        video_stats.sort(key=lambda v: v.get(args.order_by, 0), reverse=reverse)

    return {
        "type": "videos",
        "channel": channel_stats["title"],
        "data": video_stats,
    }


def cmd_video(youtube, args) -> dict:
    """単一動画の統計を取得する。"""
    stats = get_video_stats_by_id(youtube, args.video_id)
    return {
        "type": "video",
        "data": stats,
    }


def cmd_search(youtube, args) -> dict:
    """チャンネル内動画を検索する。"""
    results = search_videos(
        youtube,
        channel_id=args.channel_id,
        query=args.query,
        order=args.order,
        limit=args.limit,
    )

    # 検索結果の動画 ID で統計情報も取得
    if results:
        video_ids = [v["video_id"] for v in results]
        stats = get_video_stats(youtube, video_ids)
        stats_map = {s["video_id"]: s for s in stats}
        for v in results:
            s = stats_map.get(v["video_id"], {})
            v["view_count"] = s.get("view_count", 0)
            v["like_count"] = s.get("like_count", 0)
            v["comment_count"] = s.get("comment_count", 0)

    return {
        "type": "search",
        "channel_id": args.channel_id,
        "query": args.query,
        "data": results,
    }


# --- 出力フォーマッタ ---


def format_channel_markdown(result: dict) -> str:
    """チャンネル統計を Markdown で出力する。"""
    d = result["data"]
    lines = [
        f"## YouTube チャンネル統計",
        f"### {d['title']}",
        "",
        f"| 項目 | 値 |",
        f"| --- | --- |",
        f"| チャンネル ID | {d['channel_id']} |",
        f"| 登録者数 | {_fmt_num(d['subscriber_count'])} |",
        f"| 動画数 | {_fmt_num(d['video_count'])} |",
        f"| 総視聴回数 | {_fmt_num(d['view_count'])} |",
        f"| 開設日 | {d['published_at'][:10]} |",
    ]
    if d["description"]:
        lines.extend(["", f"**概要**: {d['description']}"])
    return "\n".join(lines)


def format_videos_markdown(result: dict) -> str:
    """動画一覧を Markdown テーブルで出力する。"""
    lines = [
        f"## YouTube 動画統計 - {result['channel']}",
        f"取得件数: {len(result['data'])}",
        "",
        "| タイトル | 視聴回数 | 高評価 | コメント | 公開日 |",
        "| --- | --- | --- | --- | --- |",
    ]
    for v in result["data"]:
        title = v["title"][:50]
        lines.append(
            f"| {title} | {_fmt_num(v['view_count'])} | {_fmt_num(v['like_count'])} "
            f"| {_fmt_num(v['comment_count'])} | {v['published_at'][:10]} |"
        )
    return "\n".join(lines)


def format_video_markdown(result: dict) -> str:
    """単一動画の統計を Markdown で出力する。"""
    d = result["data"]
    lines = [
        f"## YouTube 動画統計",
        f"### {d['title']}",
        "",
        f"| 項目 | 値 |",
        f"| --- | --- |",
        f"| 動画 ID | {d['video_id']} |",
        f"| 視聴回数 | {_fmt_num(d['view_count'])} |",
        f"| 高評価数 | {_fmt_num(d['like_count'])} |",
        f"| コメント数 | {_fmt_num(d['comment_count'])} |",
        f"| 再生時間 | {d['duration']} |",
        f"| 公開日 | {d['published_at'][:10]} |",
    ]
    return "\n".join(lines)


def format_search_markdown(result: dict) -> str:
    """検索結果を Markdown テーブルで出力する。"""
    query_info = f" (検索: {result['query']})" if result.get("query") else ""
    lines = [
        f"## YouTube 検索結果{query_info}",
        f"取得件数: {len(result['data'])}",
        "",
        "| タイトル | 視聴回数 | 高評価 | コメント | 公開日 |",
        "| --- | --- | --- | --- | --- |",
    ]
    for v in result["data"]:
        title = v["title"][:50]
        lines.append(
            f"| {title} | {_fmt_num(v.get('view_count', 0))} | {_fmt_num(v.get('like_count', 0))} "
            f"| {_fmt_num(v.get('comment_count', 0))} | {v['published_at'][:10]} |"
        )
    return "\n".join(lines)


def _fmt_num(value) -> str:
    """数値をカンマ区切りでフォーマットする。"""
    if isinstance(value, str):
        if value == "非公開":
            return value
        try:
            value = int(value)
        except ValueError:
            return value
    return f"{value:,}"


FORMAT_HANDLERS = {
    "channel": format_channel_markdown,
    "videos": format_videos_markdown,
    "video": format_video_markdown,
    "search": format_search_markdown,
}


def format_csv_generic(result: dict) -> str:
    """結果を CSV で出力する。"""
    data = result["data"]
    if isinstance(data, dict):
        data = [data]
    if not data:
        return "データがありません。"

    output = io.StringIO()
    writer = csv.DictWriter(output, fieldnames=data[0].keys())
    writer.writeheader()
    for row in data:
        writer.writerow(row)
    return output.getvalue()


def format_json_generic(result: dict) -> str:
    """結果を JSON で出力する。"""
    return json.dumps(result, ensure_ascii=False, indent=2)


def format_output(result: dict, fmt: str) -> str:
    """結果を指定形式で出力する。"""
    if fmt == "csv":
        return format_csv_generic(result)
    if fmt == "json":
        return format_json_generic(result)
    handler = FORMAT_HANDLERS.get(result["type"], format_videos_markdown)
    return handler(result)


def main():
    parser = argparse.ArgumentParser(
        description="YouTube チャンネル・動画の統計データを取得して表示する",
        formatter_class=argparse.RawDescriptionHelpFormatter,
    )

    # 認証オプション（共通）
    auth_group = parser.add_argument_group("認証")
    auth_group.add_argument(
        "--api-key",
        default=None,
        help="YouTube Data API キー（未指定時: YOUTUBE_API_KEY 環境変数）",
    )
    auth_group.add_argument(
        "--credentials",
        default=None,
        help="サービスアカウント JSON パス（未指定時: GOOGLE_APPLICATION_CREDENTIALS 環境変数）",
    )

    # 出力オプション（共通）
    parser.add_argument(
        "--format",
        choices=["markdown", "csv", "json"],
        default="markdown",
        help="出力形式（デフォルト: markdown）",
    )

    subparsers = parser.add_subparsers(dest="command", help="サブコマンド")

    # channel サブコマンド
    p_channel = subparsers.add_parser("channel", help="チャンネル統計を取得")
    p_channel.add_argument("channel_id", help="YouTube チャンネル ID")

    # videos サブコマンド
    p_videos = subparsers.add_parser("videos", help="動画一覧と統計を取得")
    p_videos.add_argument("channel_id", help="YouTube チャンネル ID")
    p_videos.add_argument(
        "--limit", type=int, default=25, help="取得件数（デフォルト: 25）"
    )
    p_videos.add_argument(
        "--order-by",
        choices=["view_count", "like_count", "comment_count", "published_at"],
        default=None,
        help="ソート対象",
    )
    p_videos.add_argument("--asc", action="store_true", help="昇順ソート")

    # video サブコマンド
    p_video = subparsers.add_parser("video", help="単一動画の統計を取得")
    p_video.add_argument("video_id", help="YouTube 動画 ID")

    # search サブコマンド
    p_search = subparsers.add_parser("search", help="チャンネル内動画を検索")
    p_search.add_argument("channel_id", help="YouTube チャンネル ID")
    p_search.add_argument("--query", "-q", default=None, help="検索クエリ")
    p_search.add_argument(
        "--order",
        choices=["date", "viewCount", "rating", "relevance"],
        default="date",
        help="ソート順（デフォルト: date）",
    )
    p_search.add_argument(
        "--limit", type=int, default=25, help="取得件数（デフォルト: 25）"
    )

    args = parser.parse_args()

    if not args.command:
        parser.print_help()
        sys.exit(1)

    youtube = get_client(args)

    commands = {
        "channel": cmd_channel,
        "videos": cmd_videos,
        "video": cmd_video,
        "search": cmd_search,
    }

    result = commands[args.command](youtube, args)
    print(format_output(result, args.format))


if __name__ == "__main__":
    main()
