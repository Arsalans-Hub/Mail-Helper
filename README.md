# Mail Helper: Helping seniors keep up with bills that come in the mail
(Arsalan Kamal, Quynh Nguyen, Srikar Kusampudi, Jaiden Pascua)

**AI for Social Good project** · SDG 10 (Reduced Inequalities) · SDG 1 (No Poverty)
Team: TODO · Members: TODO

Mail Helper is a small prototype we built in Google Colab. You take a photo of a letter, and it figures out whether the letter is a bill, how much is owed and when it's due. Then it writes a short explanation in Spanish and adds calendar reminders. If a letter looks risky or confusing, a family member checks it first.

**Links:** [Notebook](mail_helper_prototype.ipynb) · [Outputs](outputs/) · [Test letters](bills/) · [Slides](https://www.canva.com/design/DAHcb82Lq7w/p8jrke0EJgJbXfWrcpOeYw/edit)

![The 12 test letters](docs/01_letters.png)

---

## Problem

Our user is Rosa, a made-up 74-year-old who lives alone in East San José. Spanish is her first language. Her husband used to take care of the bills, and since he passed away she's been handling the mail herself. Every month she gets bills for power, water, internet, medical visits and a credit card, all in English. Mixed in with those are ads and the occasional scam letter that looks a lot like a real bill.

The information she needs is technically there. The problem is that it's hard for her to understand (English, plus words like "therms," "minimum payment" or "Explanation of Benefits"), and nothing reminds her when something is due. So she can miss a due date, pay the wrong amount, pay something that isn't actually a bill, or pay a scammer.

Some numbers on why this matters locally:
- 16.3% of people in Santa Clara County are 65 or older ([U.S. Census QuickFacts](https://www.census.gov/quickfacts/fact/table/santaclaracountycalifornia/AGE775224)).
- About 366,000 people in the county have limited English, and Spanish is the most common language in that group (37%), followed by Vietnamese and Chinese ([LEP.gov](https://lep.gov/node/716)).
- Fraud losses reported by people 60 and older went from $600 million in 2020 to about $3 billion in 2025 ([FTC](https://consumer.ftc.gov/consumer-alerts/2026/11/new-report-ftcs-work-protect-older-adults)).

### Compared with simpler options

| Option | Works well if... | Why it falls short for Rosa |
|---|---|---|
| Paper calendar, read each letter | you read English comfortably | she can't always tell which date or amount is the important one |
| A family member checks the mail every week | someone lives close by and has time | a final notice can give you only 7 days |
| Paperless billing and autopay | you bank online | she uses paper mail, and autopay doesn't help with medical letters, ads or scams |
| Phone camera translation (Google Lens) | you just need the words translated | it translates everything but doesn't tell her what to do or remind her |

The simple option is sometimes enough. If a bill is already on autopay, Rosa doesn't need our tool at all, and in our run those two letters (`bill_03`, `bill_12`) were just logged with no reminder. The tool is useful when a letter has to be understood and acted on.

## AI Capability

We used all three lab capabilities in one pipeline:

| Step | Lab | Why we used it |
|---|---|---|
| Read the photo | Lab 3, image recognition | Rosa's mail is on paper, so a photo is the easiest way to get it in. |
| Pull out the key details | Lab 2, structured extraction | Reminders need exact values (amount, due date, type of letter). A fixed schema means every answer has the same fields, so our code can check them. |
| Explain it in Spanish | Lab 1, text generation | A short note in her language tells her what the letter is and what to do. |

The order matters. The extraction step gives us values that code can check: does the date make sense, and is the amount actually printed on the letter? The Spanish note is written only from those checked values, never from the photo, so it can't add a new number. Our code also double-checks that the amount and date in the note match.

The schema keeps facts and judgments separate. Facts are things printed on the letter: sender, amount, due date, autopay, and the exact text each value came from. Judgments are the model's opinion: what type of letter it is, any red flags, and how confident it is. We check facts against the printed text, and we use judgments to decide when a person needs to look.

**Lab evidence:** TODO. Add a sentence or two about something you noticed in your own labs, for example: "In Lab 2 the model filled in every field even when the complaint was vague, so we added rules telling it to leave fields empty when it isn't sure."

## Workflow

```mermaid
flowchart LR
    A[Photo of letter] -->|image + instructions + schema| B[Gemini API<br/>Lab 3 + Lab 2]
    B -->|JSON record| C[Python checks]
    C --> D{Routing rules}
    D -->|READY| G[Gemini API<br/>Lab 1 Spanish note]
    D -->|AUTOPAY| L[Logged, no reminder]
    D -->|REVIEW| R[Family member<br/>approves or rejects]
    R -->|approve| G
    R -->|reject| N[Note: don't pay yet]
    G -->|number check| H[.ics calendar reminders]
```

### What stays in Colab and what goes to Gemini

| Stays in Colab | Sent to Gemini | Comes back |
|---|---|---|
| answer key, checks, routing rules, review decisions, bill log, reminders | 1st call: the photo, our instructions and the schema. 2nd call: only the checked values | 1st call: a JSON record. 2nd call: a short Spanish note |

### Step by step

1. **Input:** a photo from the `bills/` folder. We used 12 letters; 11 are fake ones we made and one is PG&E's public sample bill.
2. **First API call (`extract`):** sends the photo with our instructions and the `BillExtraction` schema, asks for JSON back, and sets temperature to 0 so the answers stay consistent. We used `gemini-3.5-flash-lite` on the free tier.
3. **Checks in Python:**
   - the due date has to be a real date, no more than 30 days in the past or 120 days ahead
   - the amount has to be between $0 and $10,000 and has to match the text it was copied from (works for both `$1,250.00` and `$1.250,00`)
   - a bill has to have both an amount and a due date
4. **Routing:** a letter goes to REVIEW if any check failed, the model wasn't highly confident, it's a final notice, possible scam, "not a bill" or unclear letter, it has red flags, or it's due in 3 days or less. Otherwise it's AUTOPAY (just logged) or READY.
5. **Human review:** a family member approves or rejects everything in the review queue (`HUMAN_DECISIONS` in the notebook).
6. **Second API call:** sends only the checked values, and Gemini writes a note in Spanish. If the amount or date in the note doesn't match, we use a fixed backup message.
7. **Output:** calendar reminders 7 days and 2 days before the due date, plus `bill_log.csv`, `review_queue.csv` and `summaries_for_rosa.md`.

### What happened in our final run

| Reminders set automatically | Autopay, no action | Sent to review | Approved | Rejected |
|---|---|---|---|---|
| 4 | 2 | 6 | 1 | 5 |

![Review queue](docs/04_review_queue.png)
![Spanish notes for Rosa](docs/05_notes_for_rosa.png)

TODO (optional): add a screenshot of one reminder opened in Google Calendar.

## Edge Case Test

We asked Gemini to play a tester and try to break our first set of instructions (V1). It suggested things like junk mail with a big dollar amount, letters in Spanish, autopay notices, minimum payment vs. total balance, and situations where the model would sound sure of itself but be wrong. The full prompt and answer are in [`outputs/edge_case_elicitation.md`](outputs/edge_case_elicitation.md).

**Run 1 (8 letters).** We started with normal bills, an autopay bill, an insurance letter that says "THIS IS NOT A BILL," a final notice, a credit card statement (minimum vs. total), a gift-card scam, and PG&E's sample page with `mm/dd/yyyy` placeholders instead of real dates. V1 got all 8 right, so these letters didn't show us any problems ([run 1 results](outputs/run1_original_8_letters/)).

**Run 2 (12 letters).** So we made four harder letters based on Gemini's suggestions: a "pre-approved for $5,000" credit card ad, a water bill where the due date is smudged, a Spanish clinic bill (`$1.250,00`, due `05/12/2026`), and a statement where the fine print says it's paid automatically. We also added four new rules to the instructions (V2).

![V1 vs V2 scores](docs/02_v1_vs_v2_scores.png)

### The problem we found

Both versions got the actual values right. Neither one created a reminder with a wrong amount or date. But V1 said it was highly confident on two letters where it couldn't read the due date. It called the smudged water bill "a clear water service bill with high confidence" and described the PG&E placeholder page as a standard statement, also with high confidence.

![V1 confidence vs V2](docs/03_misleading_confidence.png)

This matters because if our system had trusted that confidence, a letter with a missing or guessed date could have gone straight to Rosa with a wrong reminder, or with no reminder at all. In V1, what actually caught it was our Python check ("a bill with no due date goes to review"), not the AI.

### What we changed

We kept the Python check and added this rule to the instructions: if any part of the amount or due date is blurry, leave it empty, set confidence to low, and never fill in something you can't read. When we ran it again, V2 marked both letters as "unclear" with low confidence and explained why. Now the AI's own judgment agrees with our safety check instead of contradicting it.

### Risks we still see

- **Our test images were clean.** We made them on a computer. Real phone photos with glare, bad angles or folds could be harder, and we haven't tested those.
- **We tested only one kind of scam.** Ours was easy to spot (gift cards, 48-hour deadline). A scam that copies a real company's logo and account number might be labeled a real final notice.
- **The scam letter wasn't marked urgent.** It had no due date the code could read, so it went into the queue as normal priority. If the reviewer only checks once a week, they might see it late.
- **Tone wasn't consistent.** One Spanish note (`bill_07`) used informal "tú" while the rest used the more respectful "usted." Our check only looks at numbers, so it didn't catch this.
- **Small test.** 12 letters and one model isn't enough to say it would work on other models or other kinds of mail.

## Oversight and Tradeoff

**Who's in charge:** a family member Rosa trusts (or a volunteer from a senior center) sets up the tool and does the reviewing. The AI helps with the decision but doesn't make it. It never pays anything, and it never sets a reminder for a risky letter by itself.

**What sends a letter to a person (these are coded rules, not up to the AI):**
- any failed check (bad date, strange amount, or a number that isn't on the letter)
- confidence below "high"
- the letter is a final notice, a possible scam, not a bill, or unclear
- any red flag
- due in 3 days or less

**What the reviewer does:** compares the photo with what the AI pulled out, approves or rejects it, and writes a short note that gets included in Rosa's Spanish message. For final notices and possible scams, they also call Rosa.

**The tradeoff:** half the letters (6 of 12) went to a person, even though the AI got all of them right. That's the cost of not trusting the AI's confidence. More reviewing means fewer bad reminders, but Rosa waits longer for answers and depends more on her family, which is the opposite of what the tool is supposed to do. A paid bill-paying service would probably be more accurate, but most seniors on a fixed income can't pay for that every week. There's also a privacy concern with sending photos of personal mail to an outside AI service. A real version would need Rosa's consent, limits on how long data is kept, and a paid plan that doesn't use her data for training.

---

## How to run it

1. Open the notebook in Colab: [open in Colab](https://colab.research.google.com/github/Arsalans-Hub/Mail-Helper/blob/main/mail_helper_prototype.ipynb).
2. Add your Gemini key: click the 🔑 icon, add a secret named `GEMINI_API_KEY`, and turn on notebook access. The notebook never prints or saves the key.
3. Click **Runtime → Run all.** It pulls the letters from this repo, makes about 37 API calls and takes about 12 minutes on the free tier. The "today" date is fixed at 2026-12-01 so the results come out the same every time.

## What's in this repo

```
mail_helper_prototype.ipynb          notebook with the outputs from our final run
bills/                               the 12 test letters
outputs/                             bill log, review queue, reminders, scores, raw AI answers, Spanish notes
outputs/run1_original_8_letters/     our first run, kept for comparison
tools/make_bills.py                  the script that makes the fake letters
docs/                                images used in this README
```

## Data and privacy

- All letters except `bill_08` are fake. We made up every company, name, address and account number (`tools/make_bills.py`).
- `bill_08` is a page from PG&E's public sample bill, which only has placeholder information.
- There are no API keys, real bills or personal information in this repo.

## How we used AI

TODO: check this and change it to match what your team actually did.

We used Claude (Anthropic) to help write the notebook code, make the fake letters and draft this README. We picked the problem and the persona, ran the notebook ourselves in Colab, checked every result against our answer key (`EXPECTED` in the notebook), made the review decisions, and read through the Spanish notes and reminder files. When the first run didn't show any problems, we used Gemini's edge-case suggestions to make four harder letters and ran it again. During the second run we found and fixed a bug where the reminders folder wasn't being created on a fresh Colab session.
