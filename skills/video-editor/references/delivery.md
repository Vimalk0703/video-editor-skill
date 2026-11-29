# Delivery

## Contents
- Formats
- Safe zones
- Encoding
- The chat copy
- Where to save
- Extra formats

## Formats

| Platform | Canvas | fps | Notes |
|---|---|---|---|
| Instagram Reels, TikTok, YouTube Shorts | 1080 x 1920 (9:16) | match source, usually 30 | H.264, AAC, up to 3 min for Reels and Shorts |
| YouTube | 1920 x 1080 or 3840 x 2160 (16:9) | match source | chapters in the description |
| Feed (Instagram, LinkedIn) | 1080 x 1350 (4:5) or 1080 x 1080 | 30 | captions matter more, often muted |

Match the source frame rate unless asked. Downscale 4K to 1080 for social; platforms re-encode anyway.

## Safe zones

Platforms draw their interface over the video. On 1080 x 1920, keep text, faces and key visuals inside
roughly x 60 to 940 and y 220 to 1500 (top bar, bottom caption and audio line, right action rail). TikTok's
bottom band is slightly taller, Shorts similar. `qa.py --platform reels|tiktok|shorts` draws the zone for
each. When in doubt, keep it centred.

## Encoding

`compose.py` writes H.264 high profile, yuv420p, CRF 18, AAC 192 kbps, `+faststart`. That is the master
for upload.

## The chat copy

Chat attachments are often capped around 30 MB. `deliver.py --max-mb 29` runs a two pass encode at the
bitrate that fits the duration (it keeps audio at 128 kbps). A 75 s reel fits at about 2.8 Mbps video.

## Where to save

- Send the chat copy in the conversation.
- Save the full file to the folder in the style profile (for example `~/Videos/Edits`), named
  `<Topic>_<platform>.mp4`. If the folder is on the user's own computer and you run in the cloud, use the
  host's file bridge to write it there, or tell the user where to find it.
- Keep `edit/` intact so the next round of changes is fast.

## Extra formats

Each extra format is its own pass: its own canvas, its own crop (follow the face), its own graphic renders
(graphics designed for 9:16 do not fit 16:9). Do not stretch.
