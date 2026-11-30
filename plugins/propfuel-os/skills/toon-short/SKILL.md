---
name: toon-short
description: "TOON cartoon Shorts: turns one true story (an association, client, founder or history story) into a 60-90s vertical cartoon that looks hand-inked like an old animated cel, drawn entirely in code (Python SVG + ffmpeg; no AI image/video tools, no stock). Writes the script and three titles, designs an original caricature cast and sets with a locked palette, builds a shot list and contact sheet, then renders 1080x1920 with yellow word-timed captions. Use when someone asks for a TOON, a cartoon Short, a hand-drawn or hand-inked cartoon video, a story cartoon, or a cartoon of a client or founder story."
---
# TOON cartoon Short

A 60-90s vertical cartoon of ONE true story with a twist, hand-inked cel look, drawn fully in code. For YouTube Shorts / Reels / TikTok and as a story asset (client turnaround, founder origin, association history). Full prompt: [prompt.md](prompt.md) (verbatim, credit @treyscalez on X). Source: Google Doc "TOON Guide: the free Claude prompt for viral cartoon Shorts".

## Inputs
- The story: a true event, legend, "what if", or a topic (Claude pitches 5 ideas).
- Length: 60-90s default, or a 10s test scene.
- Voice: uploaded VO, a script to record, or captions only.
- Optional: SFX pack, reference frames (study at full size and pixel level first).
- PropFuel stories: facts from Gong / case studies / the OS (`get_knowledge`, `get_case_studies`); never invented. Stats per the brand rules (12% vs 0.98%, 370+ associations).

## Setup
- Claude Code with Python 3 (Pillow, numpy), ffmpeg, rsvg-convert (`brew install librsvg`). Whisper optional for word timing. Runs on a laptop, no GPU.

## Steps
1. **10-second test first.** Paste prompt.md, answer the length with: "Make a 10 second test scene first. One character, one set, one expression change, captions on." Check faces read as smug/angry/shocked and the ink looks hand-drawn. Fix style here, not on the 90s cut.
2. **Pick the story shape** (steal the shape, never the story or characters):
   - Someone did something crazy for a reason nobody expected.
   - A whole town or crowd did something shocking.
   - An ordinary person became a hero, millionaire or legend.
   - A huge result from a small act.
   - A smart person's dumb mistake / creator destroyed by his creation.
   - Business version: how a founder started, a client's turnaround, an origin story.
3. **Run the full prompt** (prompt.md, all six parts in one message). Gates inside it, each waits for a yes: script + 3 titles → cast/set design sheet with locked palette → shot list + one-still-per-shot contact sheet → render + list of what came out weaker.
4. **Post** (if posting): 1080x1920, 60-90s; pick the title with the strangest twist; custom thumbnail = one big word over the lead's face; volume (daily for two weeks) finds the winner; when one pops, make the next three in the same shape.

## Standards
- Title formulas: "He [did X] for [Y]", "How [someone] [outcome]", "Why millions [react] to [thing]", "The [superlative person]'s [opposite] mistake".
- Script: open mid-worst-moment, present tense, one line; ~3.5 words/sec (60s ≈ 210 words); one closing line that lands the point.
- Look: thin sepia ink (#170b08), never thick sticker outlines; 4-5 locked flat colours; big caricature heads, small features; ticks/dots not hatching; yellow #ffe21a captions, 1-3 words, lower middle, clear of faces and hands.
- Motion: picture changes ~every 2.3s, something moves in 95% of frames, no hard cuts (4-6 frame whips), camera never still.
- New cast and sets every story; never reuse, never copy a channel's characters (gets videos claimed, channels flagged).

## Corrections (newest first)
- 2026-11-30: Never draw a real living person, so real clients/staff in a PropFuel story become original invented caricatures (unnamed or role-named). Why: the prompt's own rule; also client likeness needs consent.

## Examples
- Proof (from the guide): a channel in this style (Zelva) posted 12 Shorts in under two weeks, 8.5M views, top Short 2.3M, 26K subs.

## Before it ships
- Nothing posts without Alex OKing the exact file (PropFuel videos need approval).
- A named client story needs the client's written consent, same as testimonials.
- Frame QA: look at the contact sheet and a few full-size stills before showing anyone; check captions inside the 9:16 safe zone (see vertical-safe-zones).
- Every true-story fact checked; list anything unconfirmed.

## Changelog
- 2026-11-30: Created from the TOON Guide Google Doc, from Alex's session.
