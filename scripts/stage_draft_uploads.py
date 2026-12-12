#!/usr/bin/env python3
"""Validate episode deliverables and stage video/cover into browser_sandbox/uploads.

Why this script exists:
  Antigravity's `browser` subagent is sandboxed and can ONLY upload files placed
  inside `<Artifact Directory Path>/browser_sandbox/uploads/<single_segment_filename>`.
  Furthermore, `browser_sandbox/uploads/` is wiped automatically on cross-domain
  navigation and whenever a subagent turn exits (such as pausing for WeChat QR login).
  Run (or re-run) this script right before invoking or resuming the browser subagent.

Usage:
  python3 ~/.gemini/config/skills/wechat-channels-video-publisher/scripts/stage_draft_uploads.py \
    --episode-dir /path/to/episode \
    --artifact-dir /Users/.../.gemini/antigravity/brain/<conversation-id> \
    [--title-index 1]
"""
from __future__ import annotations
import argparse
import json
import pathlib
import re
import shutil
import sys


def parse_post_md(post_path: pathlib.Path, title_index: int = 1) -> dict:
    raw = post_path.read_text(encoding="utf-8")

    # 1. Extract short title candidates under Section 一
    sec1_m = re.search(r"^##\s*一、.*?\n([\s\S]*?)(?=^##\s*二、|\Z)", raw, re.M)
    sec1 = sec1_m.group(1) if sec1_m else ""
    candidates: list[str] = []
    for line in sec1.splitlines():
        m = re.match(r"^\s*\d+[.、]\s*(.+)$", line.strip())
        if not m:
            continue
        item = m.group(1).strip()
        item = re.sub(r"（[^）]*\d+\s*字[^）]*）\s*$", "", item).strip()
        item = item.strip("*` ").strip()
        item = re.sub(r"^【[^】]+】\s*", "", item)
        if item:
            candidates.append(item)

    if not candidates:
        sys.exit(f"ERROR: Could not parse any short title candidates from {post_path}")

    idx = max(0, min(len(candidates) - 1, title_index - 1))
    short_title = candidates[idx]
    if len(short_title) > 16:
        compact = re.sub(r"\s+([A-Za-z0-9]+)\s+", r"\1", short_title)
        compact = re.sub(r"([A-Za-z0-9]+)\s+", r"\1", compact)
        compact = re.sub(r"\s+([A-Za-z0-9]+)", r"\1", compact)
        short_title = compact

    # 2. Extract video description under Section 二
    sec2_m = re.search(r"^##\s*二、.*?\n([\s\S]*?)(?=^---|^##\s*三、|\Z)", raw, re.M)
    if not sec2_m:
        sys.exit(f"ERROR: Could not find Section 二 (视频号发布正文) in {post_path}")
    desc = sec2_m.group(1).strip()
    fence_m = re.match(r"^```[a-zA-Z]*\n([\s\S]*?)\n```$", desc)
    if fence_m:
        desc = fence_m.group(1).strip()

    hashtags = re.findall(r"#([^\s#]+)", desc)

    # 3. Extract pinned comment under Section 三 (optional reference)
    sec3_m = re.search(r"^##\s*三、.*?\n([\s\S]*?)\Z", raw, re.M)
    pinned_comment = ""
    if sec3_m:
        pinned_comment = sec3_m.group(1).strip()
        fence3 = re.match(r"^```[a-zA-Z]*\n([\s\S]*?)\n```$", pinned_comment)
        if fence3:
            pinned_comment = fence3.group(1).strip()

    return {
        "short_title": short_title,
        "short_title_length": len(short_title),
        "short_title_valid": len(short_title) <= 16,
        "all_short_titles": candidates,
        "description": desc,
        "hashtags": hashtags,
        "pinned_comment": pinned_comment,
    }


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--episode-dir", required=True, help="Episode project root containing out/ and post.md")
    ap.add_argument("--artifact-dir", required=True, help="Current conversation Artifact Directory Path")
    ap.add_argument("--title-index", type=int, default=1, help="1-based short title option index from post.md")
    args = ap.parse_args()

    ep_dir = pathlib.Path(args.episode_dir).expanduser().resolve()
    art_dir = pathlib.Path(args.artifact_dir).expanduser().resolve()

    video_path = ep_dir / "out" / "video.mp4"
    cover_path = ep_dir / "out" / "cover.png"
    post_path = ep_dir / "post.md"
    ep_json_path = ep_dir / "src" / "episode.json"

    for p, label in [(video_path, "Video MP4"), (cover_path, "3:4 Cover PNG"), (post_path, "post.md")]:
        if not p.exists() or p.stat().st_size == 0:
            sys.exit(f"ERROR: Missing or empty {label}: {p}")

    parsed = parse_post_md(post_path, args.title_index)
    if not parsed["short_title_valid"]:
        sys.exit(
            f"ERROR: Selected short title '{parsed['short_title']}' is {parsed['short_title_length']} chars "
            f"(exceeds WeChat Channels 16-char hard limit). Edit post.md first."
        )

    uploads_dir = art_dir / "browser_sandbox" / "uploads"
    uploads_dir.mkdir(parents=True, exist_ok=True)

    staged_video_name = "episode_video.mp4"
    staged_cover_name = "episode_cover.png"
    shutil.copy2(video_path, uploads_dir / staged_video_name)
    shutil.copy2(cover_path, uploads_dir / staged_cover_name)

    ep_meta = {}
    if ep_json_path.exists():
        ep_meta = json.loads(ep_json_path.read_text(encoding="utf-8"))

    payload = {
        "target_url": "https://channels.weixin.qq.com/platform/post/create",
        "staged_uploads_dir": str(uploads_dir),
        "video_upload_filename": staged_video_name,
        "cover_upload_filename": staged_cover_name,
        "video_size_mb": round(video_path.stat().st_size / (1024 * 1024), 2),
        "cover_size_mb": round(cover_path.stat().st_size / (1024 * 1024), 2),
        "series_label": ep_meta.get("seriesLabel", ""),
        "cover_tags": ep_meta.get("cover", {}).get("tags", []),
        **parsed,
    }
    print(json.dumps(payload, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
