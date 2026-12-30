#!/usr/bin/env python3
"""Mathom: copy the YouTube "Mathom" playlist into Jotter.

New playlist videos are added with `bmk add ... -t youtube,mathom`.

Duplicates are spotted by YouTube video ID, so youtu.be/X, watch?v=X&t=30s and
shorts/X all count as the same video, whether it came from the playlist or was
added by hand with bmk or the bookmarklet.

Environment:
  MATHOM_PLAYLIST_ID  ID of the public "Mathom" playlist (the bit after list= in its URL)
"""

import os
import re
# subprocess only ever gets argument lists, never a shell.
import subprocess  # nosec B404
import sys
import urllib.request
from xml.etree import ElementTree  # nosec B405

TAGS = "youtube,mathom"
NS = {"atom": "http://www.w3.org/2005/Atom", "yt": "http://www.youtube.com/xml/schemas/2015"}
VIDEO_ID = re.compile(r"(?:v=|youtu\.be/|shorts/|embed/|live/)([A-Za-z0-9_-]{11})")


def video_id(url):
    match = VIDEO_ID.search(url)
    return match.group(1) if match else None


def canonical_url(vid):
    return f"https://www.youtube.com/watch?v={vid}"


def mathom_bookmarks():
    """Return [{title, url}] for every bookmark tagged mathom, parsed from `bmk list`."""
    out = subprocess.run(
        ["bmk", "list", "-t", "mathom"], capture_output=True, text=True, check=True  # nosec B603 B607
    ).stdout
    bookmarks = []
    for block in out.split("\n\n"):
        lines = block.strip().splitlines()
        if len(lines) >= 2 and lines[0].startswith("["):
            title = lines[0].split("] ", 1)[-1]
            bookmarks.append({"title": title, "url": lines[1].strip()})
    return bookmarks


def playlist_videos(playlist_id):
    """Yield {id, title, channel} for each video in the playlist's public RSS feed.

    The feed only holds the latest 15 videos, which is plenty for a daily run.
    """
    url = f"https://www.youtube.com/feeds/videos.xml?playlist_id={playlist_id}"
    # A fixed https URL, and YouTube's own feed: stdlib expat ignores external entities.
    with urllib.request.urlopen(url) as resp:  # nosec B310
        feed = ElementTree.parse(resp)  # nosec B314

    for entry in feed.iterfind("atom:entry", NS):
        yield {
            "id": entry.findtext("yt:videoId", namespaces=NS),
            "title": entry.findtext("atom:title", namespaces=NS),
            "channel": entry.findtext("atom:author/atom:name", default="", namespaces=NS),
        }


def copy(playlist_id):
    seen = {video_id(b["url"]) for b in mathom_bookmarks()}
    for video in playlist_videos(playlist_id):
        if video["id"] in seen:
            continue
        subprocess.run(  # nosec B603 B607
            [
                "bmk", "add", video["title"], canonical_url(video["id"]),
                "-t", TAGS, "-d", video["channel"],
            ],
            check=True,
            stdout=subprocess.DEVNULL,
        )
        seen.add(video["id"])
        print(f"added: {video['title']}")


def main():
    playlist_id = os.environ.get("MATHOM_PLAYLIST_ID")
    if not playlist_id:
        sys.exit("set MATHOM_PLAYLIST_ID")

    copy(playlist_id)


if __name__ == "__main__":
    main()
