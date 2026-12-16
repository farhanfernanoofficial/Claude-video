# Video Format

The house format for lasagna review / promo clips. Based on the **CHG NEW** edit
(`../chg-new/index.html`), which was restyled to match a reference video.

## Specs

| | |
|---|---|
| Aspect | 9:16 portrait (Reels / TikTok / Shorts) |
| Resolution | 1080 × 1920 |
| Length | ~28 s (≈24.5 s talk + ≈3.4 s CTA) |
| Language | Bahasa Melayu (casual, mixed with English) |
| Tool | HyperFrames (HTML + GSAP), rendered to MP4 |

## Structure (timeline)

| Time | Layer | What |
|---|---|---|
| 0 – end of talk | A-roll | Person tasting and talking about the lasagna. Original sound kept. |
| over the talk | B-roll | 3–4 short muted food cutaways (1.5–3 s each) with a slow push-in (scale 1.00 → 1.06). The talk keeps playing underneath. |
| whole talk | Captions | Phrase captions, timed to the word timestamps. |
| whole video | Music | Jazz / bossa nova bed. |
| last ~3.4 s | CTA | Order page clip: "Order Now www.cesthalal.com". |

### B-roll shots used (CHG NEW)

| Shot | File | When | Covers the line about… |
|---|---|---|---|
| Tray | `assets/broll_tray.mp4` | 3.30 s, 2.10 s | "daging dia banyak" (lots of meat) |
| Lift | `assets/broll_lift.mp4` | 10.06 s, 1.94 s | "cheese dia sangat banyak" (cheese pull) |
| Box | `assets/broll_box.mp4` | 15.24 s, 1.60 s | other lasagna you buy |
| Plate | `assets/broll_plate.mp4` | 18.41 s, 2.80 s | "boleh makan banyak" |

Rule of thumb: put a cutaway on the line it illustrates (meat → tray, cheese → lift/cheese pull,
"eat a lot" → plated portion).

## Caption style

- Font: **Cormorant Garamond** 600 (elegant serif), white, sentence case.
- Size: 60 px (lower captions), 66 px (opening hook at the top).
- Soft shadow: `0 2px 4px rgba(0,0,0,.55), 0 0 18px rgba(0,0,0,.35)`.
- Placement: first 1–2 phrases at the **top** (y ≈ 520 px) as the hook; the rest **low**
  (y ≈ 1160 px). Side margins 160 / 170 px.
- One short phrase at a time (2–6 words), fades in 0.14 s with a small rise, out 0.08 s.
- Keep the speaker's words, but fix spelling (e.g. whisper wrote "lazania" → **lasagna**,
  "kedenkut" → **kedekut**).

## Sound

- Keep the A-roll's own voice.
- Music: bossa nova / light jazz (`bgm_bossa_antigua.mp3`), volume **0.32** under the talk with
  a 0.8 s fade-in; up to **0.8** for the CTA, 1.4 s fade-out at the end.

## CTA

- Last ~3.4 s: screen recording of the order page.
- Text: **Order Now — www.cesthalal.com**.

## Versions of the format

- **v1** — Bold karaoke word captions, hook title, animated "Kenapa sedap?" checklist, punch-ins.
- **v2 (current)** — Restyled after the reference: serif phrase captions, lasagna B-roll,
  jazz bed, order-page CTA. Use this one.
