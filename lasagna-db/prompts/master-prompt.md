# Master Prompt — New Lasagna Video

Copy this, fill in the `[brackets]`, and send it to Claude together with the clip.

---

Make a 9:16 (1080×1920) lasagna review video with HyperFrames, in the same format as the
`chg-new` project in this repo (read `lasagna-db/format.md` and `lasagna-db/details.md` first).

**Source clip:** `[filename, e.g. IMG_1234.mp4]` — [who is talking, what they say in one line].

**Do this:**
1. Transcribe the clip (Malay, word timestamps) and fix spelling (lasagna, kedekut, etc.).
2. Phrase captions in Cormorant Garamond 600, white, soft shadow, sentence case. First
   1–2 phrases at the top as the hook, the rest low. One short phrase at a time.
3. Add 3–4 muted lasagna B-roll cutaways (1.5–3 s each, slow push-in) on the lines they
   illustrate: [meat → tray, cheese → cheese pull, "eat a lot" → plate, …].
   B-roll source: [my files: … / stock footage].
4. Bossa nova / light jazz bed at ~0.32 under the talk, up to ~0.8 for the CTA, fade out.
5. End with a ~3.4 s CTA: order page, "Order Now www.cesthalal.com". [CTA clip: …]
6. Run `npx hyperframes check`, snapshot the key moments, then render.

**Extra notes:** [anything different for this video]

After it's done, add an entry in `lasagna-db/videos/` and log this prompt in
`lasagna-db/prompts/prompt-log.md`.
