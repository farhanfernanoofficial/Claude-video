# Lasagna Video Database

The single place for everything about the lasagna videos: the format we follow, the product
details, the prompts used to make each video, and a log of every version.

Edit these files directly on GitHub (pencil icon) or ask Claude to update them.

| File | What's in it |
|---|---|
| [`format.md`](format.md) | The video format: size, length, structure, caption style, music, CTA |
| [`details.md`](details.md) | Product, brand and selling-point details to reuse in every video |
| [`prompts/master-prompt.md`](prompts/master-prompt.md) | Copy-paste prompt to make a new video in this format |
| [`prompts/prompt-log.md`](prompts/prompt-log.md) | Every prompt actually used, in order, with the result |
| [`videos/`](videos/) | One file per video: source clip, script, timings, assets, status |
| [`videos/_template.md`](videos/_template.md) | Blank entry to copy for the next video |

## Where things live

- **Video project (code):** [`../chg-new/`](../chg-new/) — the HyperFrames edit for the CHG NEW clip.
- **Raw media (not in git):** `.mp4`, `.mov` and `.mp3` files are ignored by git (too big).
  Keep the originals in your own storage and write their names in the video's entry under
  `videos/`, so any edit can be rebuilt.

## How to add a new video

1. Copy `videos/_template.md` to `videos/<short-name>.md` and fill in what you know.
2. Start from `prompts/master-prompt.md`, fill in the blanks, and send it to Claude.
3. Paste the prompt you sent (and any follow-ups) into `prompts/prompt-log.md`.
4. When it's done, update the video's status and add the final link.
