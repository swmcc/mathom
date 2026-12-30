# Mathom

<p align="center">
  <img src="docs/hero.jpg" alt="Mathom: for the videos you've no use for yet, but couldn't bear to throw away. A brass clockwork automaton in a cosy hillside burrow files video cards tagged mathom into a drawer by lamplight, beside an old television full of thumbnails, at 3 o'clock" width="100%">
</p>

Hobbits had a word for things they had no use for but couldn't bring themselves to throw
away: *mathoms*. Old pots and odd gifts went round the Shire from hole to hole. The ones
nobody would take ended up in the Mathom-house in Michel Delving.

A YouTube video you've saved to watch later is a mathom. You'll get round to it. Probably.
Some day.

This is my mathom-house. Whatever I save, wherever I save it, ends up on one shelf in
[Jotter](https://github.com/swmcc/jotter), where I can find it again.

## Putting things in

Save a video from wherever you happen to be:

- **On the telly,** press YouTube's Save button and drop it in the **Mathom** playlist.
- **On the phone or laptop,** do the same, or skip the playlist with
  [bmk](https://github.com/swmcc/bmk):
  `bmk add "Title" "https://youtu.be/…" -t youtube,mathom`

Mathom doesn't need to know which door you used.

## What happens at night

At three in the morning, while the house is asleep, a small agent does the rounds:

1. It reads the Mathom playlist's public feed. There's no Google account, API key or
   OAuth dance, because a public playlist will tell anyone what's in it.
2. It checks each video against the register, which is every Jotter bookmark tagged
   `mathom`.
3. Anything new goes on the shelf, tagged `youtube` and `mathom`, with the channel as the
   description.

It never shelves the same thing twice. It goes by the video, not the link, so
`youtu.be/92vpwLJ1nts?t=42`, `watch?v=92vpwLJ1nts&list=…` and `shorts/92vpwLJ1nts` all
count as one mathom. That holds whether it came in through the playlist or through `bmk`.

By breakfast, last night's finds are in Jotter.

## Taking things out

The agent doesn't tell you what to watch. That's up to you.

```bash
bmk list -t mathom      # what's on the shelf
bmk delete 107          # watched it, out it goes
```

## Setting it up

You'll need Python 3 (the system one is fine, with no packages to install) and `bmk`
pointed at your Jotter.

1. Make a **public** YouTube playlist called Mathom, and save a video to it.
2. Copy the playlist ID, which is the bit after `list=` in its URL.
3. Try it by hand:

   ```bash
   MATHOM_PLAYLIST_ID=PL… python3 mathom.py
   ```

4. Put your playlist ID in `cc.swm.mathom.plist`, then let launchd run it nightly:

   ```bash
   cp cc.swm.mathom.plist ~/Library/LaunchAgents/
   launchctl bootstrap gui/$(id -u) ~/Library/LaunchAgents/cc.swm.mathom.plist
   ```

If the machine is asleep at three, launchd runs it when it wakes. Anything it shelves,
and anything that goes wrong, is written to `mathom.log`.

## Under the hill

| | |
|---|---|
| `mathom.py` | The agent: read the feed, check the register, shelve what's new |
| `cc.swm.mathom.plist` | The launchd job that wakes it at 03:00 |

## Limits

- The feed only shows the 15 most recently added videos. That's plenty for one night,
  unless you've had a very busy evening.
- The playlist has to be public. Private playlists stay behind the round door.
- Watch Later won't work, because YouTube doesn't give it a feed.
