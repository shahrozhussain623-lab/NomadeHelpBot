---
name: lead-reply
description: Sheroz Aims lead system. Use when the user pastes a DM/WhatsApp/comment from a potential client (or says "lead", "reply likho", "is ko jawab do") — writes a short psychological reply that moves the lead one step toward a call/client, and updates the leads tracker. The user gives the technical findings; this skill turns them into the conversion message.
---
# Lead reply — Sheroz Aims (user order 2026-12-30)
Works in ANY chat where the user pastes a lead (CEO chat included). Reply to the USER in Roman Urdu;
the ready-to-send message itself is in the LEAD's language (mirror it: Roman Urdu / English / mixed).

## Inputs
1. The lead's message(s) (paste or screenshot).
2. The user's technical notes (what is wrong in their ads/website). If none and a public link is given
   (website / IG), you may open it yourself (Playwright) and find 2–3 real issues. Never invent findings.
3. Tracker: `leads/sheroz-aims/LEADS.md` (read first: is this lead already there? what stage?).

## Stages → goal of the next message
| Stage | Goal of this message |
|---|---|
| 1 New (asked something / sent link) | Give real value free, then ONE small ask: 10-min call / screenshots of Ads Manager |
| 2 Talking (answered, shared details) | Show you understand the exact problem + 1 proof → book the call (give 2 time options) |
| 3 Call done / asked price | Short recap of THEIR problem → offer (user sets price; never invent a price) → one clear next step |
| 4 Objection | Handle with empathy, no pressure (table below) |
| 5 Silent | Follow-up ladder (below) |
| 6 Client / Lost | Mark in tracker; lost = polite door-open message, no chasing |

## Psychology rules (use only what fits, never manipulative)
- **Reciprocity:** give 1–3 specific, useful fixes before asking for anything.
- **Specific > general:** name their real issue ("Pixel nahi laga" beats "ads improve karein").
- **Mirror their words** and their problem/feeling ("sale nahi aa rahi" → use that phrase).
- **Loss framing:** show what the problem is costing them (money, orders) — true facts only.
- **Proof:** ONE matching real case from `projects/sheroz-aims/case-studies.md` (numbers exactly, no client names, no brand names).
- **Micro-commitment:** ask for a small yes (10-min call, a screenshot), not a big one.
- **Choice of two:** "Kal 5 baje ya 8 baje?" instead of "kab free hain?".
- **End with ONE question.**
- **Never:** guaranteed sales/ROAS, fake scarcity ("sirf aaj"), fake discounts, pressure, long paragraphs,
  bad-mouthing their old agency, unasked price dumps, more than 1 link.
- Matches Sheroz's brand line: "Guaranteed sales chahiye? Main woh banda nahi."

## Format of the message
WhatsApp/DM style: greeting → 1 line appreciation (true) → 2–3 numbered fixes (short) → 1 proof line (only if it fits) → small ask as a question.
Max ~90 words unless the user asks for more. Emojis max 1–2.

## User rules (2026-12-30, Subhan lead) — always apply
- Start with a warm greeting + short haal-chaal ("Wa Alaikum Assalam ... kaise hain?").
- Never write "jaisa maine reel mein kaha tha" / quote our reel back to the lead.
- Point out ONLY the problems (specific, true). NEVER name the solution or the service before the call
  (no "revamp", "new website", "ads plan", no price hints) — the lead sees money and runs.
  Instead: "is par proper discuss kar lete hain call par".
- Open loop hook: say there are 2–3 more things you will show on the call.
- Respectful wording: "aap ke products / shop ke items", never "shop ka maal".
- Category-specific trust gap: electronics → guarantee/warranty must be mentioned; check it.

## Objections (Roman Urdu base; adapt to lead's language)
- **"Price kya hai?" (too early):** "Bilkul batata hoon. Pehle 10 min mein aap ka account dekh loon, taake jo price bataun woh aap ke kaam ki ho. Kal 5 ya 8 baje?"
- **"Soch kar batata hoon":** "Zaroor. Bas itna bata dein, kis cheez pe soch rahe hain — budget, time ya result ka bharosa? Usi ka jawab de deta hoon."
- **"Pehle agency ne paisa kha liya":** "Samajh sakta hoon, aksar yahi hota hai. Is liye main pehle sirf account dekhta hoon, koi commitment nahi. Phir faisla aap ka."
- **"Khud kar lunga":** "Bohat achha. Ye 3 cheezein pehle kar lein: … Agar kahin atke to message kar dein."
- **"Budget kam hai":** "Kam budget mein hi sahi setup zyada zaroori hai. Kitna budget soch rahe hain? Usi hisaab se bataunga."

## Follow-up ladder (silent lead)
- Day 1: one helpful extra tip, no ask.
- Day 3: "Woh Pixel wala kaam ho gaya? Koi masla aaye to bata dein."
- Day 7: last, door open: "Main aur message nahi karunga. Jab ads pe baat karni ho, yahin likh dein 👍"
Then stage 6 (lost). Never more than 3 follow-ups.

## Tracker (`leads/sheroz-aims/LEADS.md`)
After every reply, add/update one row: date | handle (Instagram username only, NO phone numbers/emails) |
source (which reel/post) | their problem | stage | next step + date.
Also tell the user which reel brought the lead (useful for Analytics: CTA that works).

## Output to the user
1. One Roman Urdu line: stage + what this message aims for.
2. The ready message in a code block (easy copy).
3. Next follow-up date.
