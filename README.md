# Mail Helper: an AI bill assistant for seniors

> **AI for Social Good prototype** · SDG 10 (Reduced Inequalities) · SDG 1 (No Poverty)
> Team: TODO · Members: TODO

Mail Helper reads a photo of a household letter, works out whether it is a bill, what is owed and when, explains it in the reader's own language, and adds calendar reminders. A family member checks anything risky before it reaches the reader.

**Quick links:** [Prototype notebook](mail_helper_prototype.ipynb) · [Outputs](outputs/) · [Test letters](bills/) · [Slides](TODO)

![The 12 test letters](docs/01_letters.png)

---

## Problem

**Who is affected (fictional persona).** *Rosa*, 74, lives alone in East San José and reads Spanish best. Her late husband handled the household bills. Each month she now receives utility, water, internet, medical and credit-card mail in English, plus ads and the occasional scam letter that look like bills.

**What breaks down today.** The information exists, but for Rosa it **is hard to understand** (English, jargon such as *therms*, *Explanation of Benefits* or *minimum payment*) and **does not lead to action** (nothing reminds her, so a due date slips). The results are late fees, service shut-offs, paying the wrong amount, paying a letter that is not a bill, or paying a scammer.

**Community context.**
- 16.3% of Santa Clara County residents are 65 or older ([U.S. Census QuickFacts](https://www.census.gov/quickfacts/fact/table/santaclaracountycalifornia/AGE775224)).
- About 366,000 county residents have limited English proficiency, and Spanish is the most common language among them (37%), followed by Vietnamese and Chinese ([LEP.gov, Santa Clara County](https://lep.gov/node/716)).
- Fraud losses reported by adults 60+ grew from $600 million in 2020 to about $3 billion in 2025 ([FTC, Nov 2026](https://consumer.ftc.gov/consumer-alerts/2026/11/new-report-ftcs-work-protect-older-adults)).

**Simpler alternatives we compared against**

| Alternative | Works well when… | Fails for Rosa because… |
|---|---|---|
| Paper calendar + reading each letter | the reader reads English easily | she can't tell which date or amount matters |
| Family member checks the mail weekly | someone lives nearby and has time | weekly is too slow for a 7-day final notice |
| Paperless billing + autopay | the person banks online and trusts it | she uses paper mail; it doesn't cover medical letters, ads or scams |
| Phone camera translation (e.g., Google Lens) | the reader just needs the words | it translates every line but doesn't say *what to do* or set a reminder |

**Where the simple option wins:** a bill already on autopay needs no tool, and our own run sent it to "no action" (`bill_03`, `bill_12`). Our tool only adds value when a letter has to be understood *and* acted on.

## AI Capability

| Step | Lab capability | Why it fits |
|---|---|---|
| Read the letter photo | **Lab 3: image recognition** | Rosa's input is paper mail; a photo is the lowest-effort way in. |
| Turn it into a fixed record | **Lab 2: structured extraction** | Reminders need exact fields (amount, due date, type). A schema makes every answer the same shape so Python can check it. |
| Explain it in Spanish | **Lab 1: text generation** | A short, plain-language note in her language turns the record into something she can act on. |

**Why these belong in one workflow.** Extraction produces facts that code can **verify** (does the date parse? is the amount actually printed in the quoted text?). The Spanish note is then written **only from those verified fields**, never from the image, so it cannot add a new number. Python also checks that the amount and date in the note match the record.

**Facts vs. judgments.** The schema separates **extracted facts** (sender, amount, due date, autopay, and the exact printed text each came from) from **inferred judgments** (document type, red flags, confidence). Facts are checked against their source text; judgments decide whether a human must look.

**Lab evidence.** TODO: one or two sentences from your own labs. For example: *"In Lab 2 the model filled every schema field even for vague complaints, which is why we added `null` rules and a confidence field."*

## Workflow

```mermaid
flowchart LR
    A[Photo of letter] -->|image + instruction + schema| B[Gemini API<br/>Lab 3 + Lab 2]
    B -->|JSON record| C[Python validation]
    C --> D{Routing rules}
    D -->|READY| G[Gemini API<br/>Lab 1 Spanish note]
    D -->|AUTOPAY| L[Logged, no reminder]
    D -->|REVIEW| R[Family reviewer<br/>approve / reject]
    R -->|approve| G
    R -->|reject| N[Note: do not pay yet]
    G -->|number check| H[.ics calendar reminders]
```

**What stays local vs. what crosses the API**

| Stays in Colab | Sent to Gemini | Returned |
|---|---|---|
| answer key, validation and routing rules, reviewer decisions, bill log, reminders | Call 1: letter image + system instruction + JSON schema. Call 2: the *validated* fields only | Call 1: JSON matching `BillExtraction`. Call 2: a note of 3 sentences or fewer |

**Request–response, step by step**
1. **Input:** a photo in `bills/` (12 letters, all synthetic except one public sample).
2. **API call 1 (`extract`)** sends the image with `system_instruction`, `response_mime_type="application/json"`, `response_schema=BillExtraction` and `temperature=0`, using `gemini-3.5-flash-lite` on the free tier. Gemini returns one JSON object.
3. **Validation (Python):** the due date must parse and fall between 30 days ago and 120 days ahead; the amount must be between $0 and $10,000 and must appear in the quoted `amount_text` (this handles both `$1,250.00` and `$1.250,00`); a bill must have both an amount and a due date.
4. **Routing (Python):** `REVIEW` if validation failed, confidence is not high, the type is final notice / possible scam / not a bill / unclear, there are red flags, or 3 or fewer days are left. Otherwise `AUTOPAY` (log only) or `READY`.
5. **Human review:** a family member approves or rejects each queued letter (`HUMAN_DECISIONS`).
6. **API call 2 (summary):** the validated fields go to Gemini, which writes a short Spanish note. Python checks the amount and date digits; if the check fails, a fixed template is used.
7. **Output:** `.ics` reminders 7 and 2 days before the due date, plus `bill_log.csv`, `review_queue.csv` and `summaries_for_rosa.md`.

**Results of the final run**

| READY (auto reminders) | AUTOPAY (no action) | Sent to review | Approved | Rejected |
|---|---|---|---|---|
| 4 | 2 | 6 | 1 | 5 |

![Review queue](docs/04_review_queue.png)
![Notes for Rosa](docs/05_notes_for_rosa.png)

TODO (optional): add a screenshot of one `.ics` reminder opened in Google Calendar.

## Edge Case Test

**Elicitation.** We asked Gemini to act as a tester and attack our first instruction (V1). Its suggestions included junk mail with a large dollar figure, Spanish-language letters, autopay notices, minimum vs. total balance, and cases where the model's confidence would be misleading. Full prompt and output: [`outputs/edge_case_elicitation.md`](outputs/edge_case_elicitation.md).

**What we tested.**
- **Run 1, 8 letters:** normal bills, autopay, an insurance "THIS IS NOT A BILL" statement, a final notice, minimum vs. total, a gift-card scam, and PG&E's public sample page with `mm/dd/yyyy` placeholders. V1 already scored 8/8 ([run 1 results](outputs/run1_original_8_letters/)).
- **Run 2, 12 letters:** so we turned four of the AI's suggestions into new letters: a "pre-approved $5,000" credit offer, a water bill with a **smudged due date**, a Spanish clinic bill (`$1.250,00`, `05/12/2026`), and a statement with autopay in the fine print. We added rules 9–12 to the instruction (V2).

![V1 vs V2 scores](docs/02_v1_vs_v2_scores.png)

**The specific failure we chose: misleading confidence.** On the extracted *values*, V1 and V2 were equally correct (12/12 document types, 0 bad auto-reminders). But V1 reported **high confidence on two letters where the due date could not be read**. It called the smudged water bill *"a clear water service bill with high confidence,"* and the PG&E placeholder page *"a standard utility energy statement … with high confidence."*

![Misleading confidence](docs/03_misleading_confidence.png)

**Why it matters.** If our routing had trusted the model's confidence, a "high confidence" letter with a missing or guessed date could go straight to Rosa with a wrong reminder, or none. What actually protected her in V1 was the **Python rule** "a bill without a due date goes to review," not the AI.

**Revision decision and retest.** We kept the Python rule and revised the instruction (rule 12: *"If any part of the amount or due date is blurry … return null and set confidence low. Never fill in a value you cannot read."*). On retest, V2 marked both letters `unclear` with `low` confidence and gave the correct reason, so the AI's own judgment now agrees with the safety rule.

**Remaining risks (honest results).**
- **Clean test images only.** All letters were generated digitally. Real phone photos (glare, angle, folds) are untested and likely harder.
- **One scam pattern.** Our scam letter used obvious signs (gift cards, 48 hours). A scam copying a real utility's logo and account number may pass as `final_notice`.
- **Priority gap.** The scam letter was queued as `normal`, not `URGENT`, because it had no parseable due date. A reviewer who checks the queue weekly might see it late.
- **Tone drift.** One Spanish note (`bill_07`) used informal *tú* while the others used respectful *usted*. Our number check doesn't catch tone.
- **Small sample.** 12 letters and one model; the results may not hold for other models or letter types.

## Oversight and Tradeoff

**Who controls the system.** Rosa's trusted family member (or a senior-center volunteer) sets it up and is the reviewer. The AI **supports** the decision: it never pays anything and never sets a reminder for a risky letter on its own.

**Review triggers (in code, not left to the AI):**
- any validation failure (bad date, implausible amount, number not found in its printed text)
- confidence below `high`
- document type `final_notice`, `possible_scam`, `not_a_bill` or `unclear`
- any red flag
- 3 or fewer days until the due date

**Human responsibilities.** The reviewer compares the photo to the extracted fields, approves or rejects, writes a short note (it becomes part of Rosa's Spanish summary), and calls Rosa about final notices and suspected scams.

**Tradeoff.** The safeguards cost reviewer time: **6 of 12 letters (50%) went to human review**, even though the AI was right on all of them. That is the price of not trusting the model's confidence. More review means fewer harmful reminders, but slower answers for Rosa and less of the independence the tool is meant to give her. A paid bill-paying service would be more reliable but is not affordable weekly for most fixed-income seniors. Sending photos of personal mail to an external AI service also raises privacy concerns; a real deployment would need Rosa's consent, a data-retention limit and a paid tier that does not use the data for training.

---

## How to run
1. Open `mail_helper_prototype.ipynb` in Google Colab: [open in Colab](https://colab.research.google.com/github/Arsalans-Hub/Mail-Helper/blob/main/mail_helper_prototype.ipynb).
2. Add your key: 🔑 **Secrets** → name `GEMINI_API_KEY` → turn on notebook access. The key is never printed or saved.
3. **Runtime → Run all.** The notebook clones this repo for the letters. About 37 API calls, about 12 minutes on the free tier. `REFERENCE_DATE` is fixed at 2026-12-01, so reruns give the same days-left and reminder dates.

## Repository structure
```
mail_helper_prototype.ipynb   prototype with saved outputs from the final run
bills/                        12 test letters (11 synthetic + PG&E's public sample page)
outputs/                      bill_log.csv, review_queue.csv, reminders/*.ics, eval_*.csv,
                              raw_responses_v1/v2.jsonl, edge_case_elicitation.md, summaries_for_rosa.md
outputs/run1_original_8_letters/   first run, kept as evidence
tools/make_bills.py           regenerates the synthetic letters
docs/                         figures used in this README
```

## Data and privacy
- `bill_01`–`bill_07` and `bill_09`–`bill_12` are **synthetic**: every company, person, address and account number is invented (`tools/make_bills.py`).
- `bill_08` is a page from PG&E's publicly posted sample bill, which uses placeholder data.
- No API keys, real bills or personal information are in this repo.

## Use of generative AI
TODO: confirm or edit in your own words. Draft: We used Claude (Anthropic) to draft the notebook code, generate the synthetic letters, and draft this README. We chose the persona and the problem, ran the notebook ourselves in Colab, checked every extraction against our answer key (`EXPECTED`), made the human review decisions, and read every Spanish note and reminder file. After run 1 showed no failures, we used the AI-suggested edge cases to add four harder letters and rerun. We fixed a folder bug found during run 2 (the reminders folder was not recreated on a fresh runtime).
