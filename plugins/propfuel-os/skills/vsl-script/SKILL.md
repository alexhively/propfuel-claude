---
name: vsl-script
description: "Writes a VSL (video sales letter) script in seven beats: intro, promise, pain, proof, plan, old way vs new way, then objections handled as think, wrong, right, proof. Use it for the video on a post-form or booked-demo page, a landing page, an SMS or email follow-up link, a sales-room video or a rep's pre-call video. Use when someone says 'VSL', 'video sales letter', 'write a script for the thank-you page video', 'pre-call video', 'video for the landing page' or 'objection video'. Facts come from the OS masters; it never invents proof."
metadata:
  version: 1.0.0
  origin: Adapted from an Arban Castillo (@arbancastillo, home-service marketing) Instagram reel on VSL structure (https://www.instagram.com/reel/Dg_TSSuxPgp/), Dec 17 2026
---

# Skill - vsl-script

## What it's for
A VSL is a short, talking-head video that does part of the sales call before the call happens. The source reel used it right after a form fill. The lead gets an SMS or email pointing to a landing page, and the video on that page walks them through the process and answers the usual questions. They then show up to the call already pre-sold.

For PropFuel, use it for:
- the page or email right after a demo request or a Chili Piper booking (the main use);
- ad landing pages (cats-ask, ai-campaign-builder);
- sales-room videos;
- a rep's pre-call video for one account;
- no-show follow-ups.

Source: Arban Castillo's reel (Instagram, @arbancastillo), saved Dec 17 2026 at Alex's request. The worked example in the reel was a water-softener company. Only the structure carries over to PropFuel; none of the example's content does.

## Inputs
- **Where it plays and who watches.** For example, the post-demo-request page for association membership and marketing staff. A cold ad page needs more proof up front; a booked-demo page needs more of the plan and the objections.
- **The speaker.** Who is on camera: Alex, a rep or a client. The script is written in that person's voice.
- **The offer and the next step.** Usually the demo call that is already booked, or the button that books one.
- **Proof you're allowed to use.** It comes from the Case Studies, Testimonials and ROI masters, and quotes are verbatim only. If the OS connector is available, pull them with `get_knowledge`, and use the Target Audience and JTBD masters for pains.
- **The real objections.** Pull them from Gong calls or sales notes, not from a guess. Ask the rep or check Gong (`gong-call-search-tool`) for what prospects actually push back on.

## The seven beats
Write the script in this order. Each beat label is a heading in the draft, so the reviewer can check each one.

1. **Intro.** Thank them for the action they just took, then say who you are in one line. *"Thanks for booking time with us. I'm ___, and I run ___ at PropFuel."*
2. **Promise.** Tell them what this video gives them. *"In the next few minutes I'll show you how it works, what working with us looks like, and answers to the questions we hear most."*
3. **Pain.** Name what they're probably living with right now, in their own words, specific and physical. Use what they see in their inbox, dashboard or board meeting, not abstractions. Close the pain beat with the costly or annoying fix they've probably already been offered or tried.
4. **Proof.** Give one or two quick, sourced proof points that people like them already got the result. Mention peers they'd recognize, the scale ("370+ associations") and a sourced stat. The job of this beat is "you just met me, so here's why you can believe me."
5. **Plan.** Lay out the plan in three steps or fewer: what happens on the call, what happens next, and how fast.
6. **Old way vs new way.** Describe how this usually goes for them in a way they'll recognize and wince at, then show the PropFuel way and why it's different. The contrast should be concrete: time, effort or the member's experience, not adjectives.
7. **Objections.** Cover as many objections as sales really hears, usually 2 to 4. Every objection uses the same four moves:
   - **What they think:** "A lot of teams think ___."
   - **Why that's wrong:** the belief, and why it doesn't hold.
   - **What's right:** the true version.
   - **Proof:** a sourced stat, a client example or a verbatim quote.
   Then end on the next step (the booked call or the button).

## PropFuel defaults (check against the masters, don't copy blindly)
- **Pain examples:** a renewal list that keeps growing, an annual survey with poor response, emails nobody opens, a board asking for engagement numbers the team can't produce, and no idea why members lapse.
- **Old way vs new way:** the old way is another long survey, another reminder email or another tool to manage. The new way is asking one question at a time inside the email and acting on each answer automatically. Check the current positioning in the OS before using either line.
- **Likely objections** (confirm them in Gong first):
  - "our members won't respond";
  - "we don't have staff time";
  - "we already have an AMS or email tool";
  - "is it worth the price?"

## Standards
- **Facts first.** Never invent a client, number, review count or quote. Every stat follows the Hard rules:
  - 12% always sits next to 0.98%;
  - use "370+ associations";
  - verbatim quotes only;
  - name clients only as the Ad Rules allow.
- **Written for speaking.** Use short sentences, contractions and words people actually say. Read it aloud and cut anything that trips. About 150 spoken words a minute; aim for 2 to 3 minutes (300 to 450 words) unless the placement needs a different length.
- **Every objection gets all four moves.** An objection with no proof is unfinished.
- **No pressure tactics.** The source's old-way example mocked high-pressure sales. Keep the contrast without fear or scare claims about members.
- **One ask.** The video ends on one next step only.
- **Pairs with:** use `storytelling` for the rehooks between beats and `brand-voice` for tone. Make captions or an edit with `reel-editor`. A drawn-in-code version would use `propfuel-motion-ad`, but no AI video ships without Alex's OK.

## Output
Write a markdown script with:
- the beat headings, the spoken lines, and optional *[on screen: ...]* notes for B-roll or text;
- a word count and an estimated run time;
- a source list that names the master behind every stat and quote.

Save it where the asset's workflow lives. For Meta ad landing pages, that's the meta-ads repo `batches/`. Otherwise it's Drive "PropFuel Marketing Content".

## Before it ships
- [ ] All seven beats are there, in order.
- [ ] The pain is in the audience's words and specific.
- [ ] Every objection has think, wrong, right and proof.
- [ ] Every number and quote is traced to a master or a verbatim transcript.
- [ ] It reads aloud in the target time.
- [ ] There's one CTA.
- [ ] It passed `Skill - brand-qa.md`.

## Changelog
- 2026-12-17 (Thu): Created from the Arban Castillo VSL-structure reel transcript (local Whisper transcription), at Alex's request.
