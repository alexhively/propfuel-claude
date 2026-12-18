---
name: sales-discovery-call
description: "Preps, runs and reviews a sales discovery call with the CLOSER structure: Clarify why they came, Label the gap, Overview past pain, Sell the outcome (not the process), Explain away concerns, Reinforce with a booked next step or a referral. Use before a demo or discovery call ('prep me for my call with X', 'discovery call plan', 'call script'), live as a talk-track cheat sheet, or after a call to score a Gong recording against the six steps and write the follow-up. Facts and proof come from the OS masters; it never invents proof."
metadata:
  version: 1.1.0
  origin: Adapted from an Alex Hormozi (@hormozi) Instagram reel on his CLOSER sales framework (https://www.instagram.com/reel/Dgi91wOoxi_/), Dec 18 2026. Structure only, written in our own words.
---

# Skill - sales-discovery-call

## What it's for
This skill gives a discovery or demo call one fixed shape, so every rep runs it the same way and every call can be scored the same way. The structure comes from Hormozi's CLOSER framework. The original was built for high-ticket, one-call closes. PropFuel sells to association teams, and those deals usually take more than one call and involve a committee. So in this version the "close" on a first call is a commitment to the next step, not a signature.

It has three modes:
1. **Prep:** a one-page call plan for a named account.
2. **Live:** a short cheat sheet of questions and closes to keep open during the call.
3. **Review:** score a call recording or transcript against the six steps and draft the follow-up.

## Inputs
- **Who and where they're from.** Pull the account from Salesforce (`salesforce-account-tool`) and HubSpot: membership size, AMS, email tool, lead source, and any past touches such as webinars, downloads or ads.
- **Why they booked.** Use the form fill, the demo request notes, the Chili Piper booking or the ad they came from.
- **Past calls.** Search Gong first (`gong-call-search-tool`, `gong-call-detail-tool`). Never re-ask something they've already answered.
- **Proof.** Use the Case Studies, Testimonials and ROI masters only, and quote people verbatim.
- **Objections.** Use `Objection Handling - Master.md`, `FAQs - Master.md` and `Sales Demo Reviews.md` in the OS. Pull them with `get_knowledge`.

## The six steps (CLOSER)

### C - Clarify why they're here
Open by finding out why they booked, and let them say it. The reason they give is the core problem the rest of the call hangs on.
- "What made you book time with us?"
- "What was going on that made today the day?"
- "You came in through ___. What caught your eye?"

Write down their words exactly. You'll play them back in L and S.

### L - Label the gap
Name where they are now and where they want to be, then get them to agree with it. The gap between the two is what they're buying.
- "So right now ___, and where you want to be is ___. Is that fair?"
- PropFuel examples: "Right now about 20% of renewals lapse and you don't know why. You want to know who's at risk before the renewal notice goes out."

Get a clear yes before you move on. If they correct you, relabel it.

### O - Overview past pain
Ask what they've already tried and why it didn't work. This is the step reps skip and the one that matters most, because it shows them their old approach is the problem, not their effort. Dig with two questions on rotation until you hit the real cause:
- "Tell me more about that."
- "Can you give me an example?"

Keep rotating them. A surface answer ("our survey response is low") usually hides the real one ("we send one 40-question survey a year and nobody on staff reads the results"). Also ask:
- "What have you tried so far?" "How did that go?"
- "What happens if this is still the same in a year?"

**Power words (`discovery-power-words`):** once you have the facts, use one sharper question to turn a polite answer into a real one:
- **Risk:** "What's at risk if renewals look the same next year?"
- **Settle:** "Is that a number you've chosen, or one you've settled for?"

Ask it, then stay quiet.

Stop when they've said the cost in their own words: lapsed dues, a board asking for numbers, staff time, members who go quiet.

### S - Sell the outcome, not the process
Hormozi's line is to sell the vacation, not the plane flight: the destination, not the security line and the bad Wi-Fi. Talk about what changes for their members and their team, in their words from C, L and O. Open it with a **reality** question so they paint the picture first: "What reality do you want for your membership team a year from now?" Leave out how the platform works, setup steps and integrations unless they ask.
- "Picture next renewal season: you already know which members are unhappy, because they told you in one click two months earlier, and someone on your team already followed up."
- Back it up with one or two sourced proof points that match their situation, such as a peer association, "370+ associations", or 12% average revenue growth next to 0.98% for the average association.
- Show only the parts of the demo that close their gap. One relevant campaign beats a full tour.

### E - Explain away concerns
If they say anything other than "yes, let's go", there's a concern. Start with a triage question:
- "Before we go further, do you see this solving what you described?"

If they say yes, move to R. If not, find the real concern and work through it with one of these five moves. Pick whichever fits; each one ends by asking again.
1. **Reason:** "What's making you hesitate?" Get the real reason, not the polite one, then answer that.
2. **Hypothetical:** "If ___ weren't an issue, would you move forward?" This tests whether the objection is the real one.
3. **Zoom out:** Go back to the gap and the cost from O. "Is ___ bigger than the renewal revenue you said you're losing?"
4. **1 to 10:** "On a scale of 1 to 10, where are you? What would make it a 10?" Then close whatever stands between them and a 10.
5. **Best case / worst case:** Walk through the realistic best and worst outcome of moving forward versus waiting. Keep it honest: no invented numbers and no scare claims about members.

Common PropFuel concerns are "our members won't respond", "no staff time", "we already have an AMS or email tool", "budget is set for the year" and "I need to bring in my ED or board". Check the current answers in the Objection Handling master. Don't improvise a claim.

**Committee deals:** "I need to talk to my ED" is a next step, not a no. Help them sell it inside: offer a short recap, a `campaign-walkthrough`, or a second call with the decision-maker.

**Before and after the price, test belief:** "Do you believe this would work for your members?" If no: "What would you need to see?" Use **deserve** ("Does your team deserve a renewal season that isn't a scramble?") only with a champion who has already shared frustration, aimed at the team or members, never the person.

### R - Reinforce
The call doesn't end with "we'll be in touch". Every call ends with a dated next step on the calendar before you hang up.
- **They're moving forward:** confirm what happens next and when, so they don't back out, and set them up to see value fast. Ask for a referral: "Who else do you know at another association dealing with this?"
- **They're not ready:** book the next meeting from this one. That might be the decision-maker call, a campaign walkthrough review or a pilot scoping call. Put it on the calendar while you're both on the line.

## Output by mode
- **Prep:** a one-page markdown call plan with:
  - account snapshot;
  - why they booked;
  - a gap hypothesis;
  - 5-6 O-questions tailored to them, including 2-3 power-word questions (risk, settle, reality, believe) and where each goes;
  - the 2 proof points to use in S;
  - the 3 most likely concerns and which close fits each;
  - the next step to aim for.
- **Live:** a cheat sheet of half a page or less: the six step names, 2 questions each, the five closes and one power-word question per word.
- **Review:** a score for each step (done, partial or missed), each with a timestamp from the transcript. Include:
  - their exact words for the core problem and the gap;
  - which concerns came up and how each was handled;
  - whether a dated next step was booked;
  - 2-3 moments where a power-word question would have deepened the answer, with the exact question to try;
  - 3 coaching notes;
  - a draft follow-up email in the rep's voice (`email-voice`) that recaps the gap and the agreed next step.

  Log the review with `log_update`. If it surfaced a new objection or a better answer, propose it for the Objection Handling master. Don't write to the master without the owner's OK.

## Standards
- **Facts first.** Never invent a client, number or quote. The Hard rules always apply:
  - 12% sits next to 0.98%;
  - use "370+ associations";
  - quotes are verbatim only;
  - name clients only as the Ad Rules allow.
- **Their words, not ours.** L and S play back what the prospect said. If the gap can't be stated in their words, O isn't done.
- **No pressure tactics.** The closes are for surfacing the real concern and answering it honestly. They're not a way to corner people. Never invent urgency, deadlines or discounts. Pricing and terms are sales leadership's call.
- **Never send or book for the rep.** The skill drafts emails and suggests times. The rep sends and books.
- **Call data stays private.** Transcripts, names and deal details never go into a repo or a public file.

## Pairs with
- `campaign-walkthrough`: the leave-behind for committee deals.
- `vsl-script`: the pre-call video, which pre-handles concerns before C.
- `hormozi-skills:objection-destroyer` and `hormozi-skills:hormozi-pitch`: deeper objection and pitch work.
- `email-voice`: follow-ups.
- `lead-intelligence`: account research.
- `discovery-power-words`: the full word bank and guardrails.

## Changelog
- 2026-12-18 (Fri): v1.1.0 — power words added from `discovery-power-words` (Madison DeCoste reel) at Alex's request: risk/settle questions in discovery, reality for the after-picture, believe around the price, deserve only if earned, one per call. Added to Prep, Live and Review output.
- 2026-12-18 (Fri): Created from the transcript of the Hormozi CLOSER reel (local Whisper transcription), at Alex's request. It was adapted for multi-call, committee B2B sales: the first-call close is a dated next step. Prep, Live and Review modes were added.
