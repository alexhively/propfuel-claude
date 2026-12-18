---
name: no-show-prevention
description: "A five-touch confirmation sequence that cuts no-shows on booked demos and sales calls. It sends a text or email 12 hours after booking (you're prepping), 24 hours after (a thumbs-up to hold the time), 12 hours before (release the slot if there's still no reply), the night before (send prep material) and the morning of (a short 'Talk today' note). It includes the 'Our appointment at 3:00 PM today.' formatting tip. Use it when someone asks to 'stop no-shows', for a 'demo confirmation sequence', 'reminder texts', 'what do I send before the call', or to set up Chili Piper or HubSpot reminders. It drafts messages and sequences; it never sends."
metadata:
  version: 1.0.0
  origin: Adapted from an Alex Hormozi (@hormozi) Instagram reel, 'Sales team hack to avoid no-shows' (https://www.instagram.com/reel/DgShHSxIu-l/), Dec 18 2026. Structure only, written in our own words; the timeline and message examples were read from the on-screen slides.
---

# Skill - no-show-prevention

## What it's for
Most no-shows aren't a no. People forget, or they never really committed. This sequence asks for a small commitment at each step, and it gives the rep a clear way out of an empty slot instead of waiting an hour for nobody.

For PropFuel, use it for:
- booked demos from the website, ads and Chili Piper;
- SDR-set meetings;
- discovery calls;
- BAMFAM next meetings booked with `sales-discovery-v2`.

## The five touches
The times run from when the meeting was booked to when the call happens. If a slot is booked less than 36 hours ahead, squeeze the timing down but keep the order. Examples below are what the touch should feel like; write each one in the rep's own voice (`email-voice`).

| # | When | What it does | Example |
|---|------|--------------|---------|
| 1 | **12 hrs after booking** | Shows you're already preparing for their call, so it feels like their meeting, not a generic slot. | "Hi ___, getting ready for our call Thursday. I pulled up how ___ runs renewals today. Anything specific you want to make sure we cover?" |
| 2 | **24 hrs after booking** | Asks for a tiny yes: a thumbs-up to keep the time. | "Want to make sure I hold this time for you. Can you give me a 👍 to confirm?" Only say other people want the slot if that's actually true. |
| 3 | **12 hrs before the call** | Still no reply? Release the slot and offer a new time, so nobody sits in an empty meeting. | "Since I didn't hear back, I've freed up our time. I know life gets busy. Want to grab tomorrow instead?" |
| 4 | **Night before** | Sends one short piece to prepare them, so they arrive warmer and already invested. | A `vsl-script` pre-call video, a `campaign-walkthrough`, or one case study for their use case. Keep it to one link. |
| 5 | **Morning of** | A two-word nudge that makes showing up the default. | "Talk today." or "Our appointment at 3:00 PM today." |

**Formatting tip (morning touch):** write it as "Our appointment at 3:00 PM today." On iPhones, the time and "today" get detected as an appointment. That makes the message stand out and helps it get past spam filtering.
- This behaviour comes from the source. We haven't tested it ourselves; check it on a test phone before relying on it.
- It's just a formatting choice. Never fake an urgent or critical-alert label.

## B2B adjustments for PropFuel
- **Channel.** Text only people who gave a mobile number and agreed to texts on the booking form. US text-message rules (TCPA, 10DLC registration) apply. For everyone else, run the same five touches by email from the rep's own inbox: short, plain text, no images.
- **Releasing the slot (touch 3).** Association staff often confirm late. Default to the soft version, which offers to move the time. A rep may keep the slot when they know there's a good reason for silence (travel, a conference week), or when the account has a high fit score.
- **Committee meetings.** If others are invited (the ED or the membership director), send touch 4 to everyone. Touches 2, 3 and 5 go to the person who booked.
- **Calendar.** The Chili Piper or Google invite is still the official record. These messages sit on top of the invite and never replace it.
- **Tracking.** Log each meeting's outcome (showed up, rescheduled, released, no-show) in HubSpot or Salesforce, so the show rate can be compared before and after.

## How to run it
1. **For one meeting:** give the prospect's name, the meeting time, the rep, the use case and any Gong or CRM context. The output is five dated, ready-to-send drafts in the rep's voice, plus the touch-4 asset to attach.
2. **As a template:** for a HubSpot sequence or workflow, write the five steps with the timing logic and the "if they replied, stop" rule. Before anything goes live, check it against the Warm Lead Sequencing master and the Outbound Sequence Rules in the OS. Building or switching on a live workflow needs the owner's OK.
3. **Review:** pull the last 30 days of booked demos and report the show rate, how many were released and rebooked, and whether each touch went out. Log the result with `log_update`.

## Standards
- **Honest only.** Never say there's demand for the time slot when there isn't, and never invent deadlines or alerts. If touch 2 has no true reason to mention, use plain "please confirm".
- **Stop when they reply.** Any reply moves them out of the sequence and into a normal conversation.
- **Never send for the rep.** The skill drafts and builds; the rep or the workflow owner sends or switches it on.
- **Contact details stay private.** No phone numbers or emails in repos or public files.

## Pairs with
- `vsl-script`: the touch-4 video.
- `campaign-walkthrough`: touch-4 material for committee deals.
- `sales-discovery-call` and `sales-discovery-v2`: the call itself and its BAMFAM.
- `email-voice`: writing in the rep's voice.

## Changelog
- 2026-12-18 (Fri): Created from the Hormozi no-show reel (local Whisper transcript plus the on-screen timeline and message slides), at Alex's request. Added for PropFuel: text-message consent and TCPA rules, an email fallback, a softer default for releasing the slot, committee recipients, CRM outcome logging, and a rule that the slot-demand line must be true.
