# Mail Helper: an AI bill assistant for seniors

> **AI for Social Good prototype** · SDG 10 (Reduced Inequalities) · SDG 1 (No Poverty)
> Team: TODO · Members: TODO

Mail Helper reads a photo of a household letter, works out whether it is a bill, what is owed and when, explains it in the reader's own language, and adds calendar reminders. A family member checks anything risky before it reaches the reader.

**Quick links:** [Prototype notebook](mail_helper_prototype.ipynb) · [Outputs](outputs/) · [Synthetic letters](bills/) · [Slides](TODO)

---

## Problem

**Who is affected (fictional persona).** *Rosa*, 74, lives alone in East San José and reads Spanish best. Her late husband handled the household bills. Each month she now receives utility, water, internet, medical and credit-card mail in English.

**What breaks down today.** The information exists, but for Rosa it **resists understanding** (English, jargon such as *therms*, *EOB* or *minimum payment*) and **fails to lead to action** (no reminder, so a due date slips). The results are late fees, service shut-offs, paying the wrong amount, or paying a letter that is not a bill at all, including scam letters that copy the look of a utility notice.

**Community context.** TODO: add 1 or 2 sourced facts about San José seniors, language access or utility shut-offs. Cite the source.

**Simpler alternatives we compared against**

| Alternative | Works well when… | Fails for Rosa because… |
|---|---|---|
| Paper calendar + reading each letter | the reader reads English easily | she can't tell which date or amount matters |
| Family member checks the mail weekly | someone lives nearby and has time | weekly is too slow for a 7-day final notice |
| Paperless billing + autopay | the person banks online and trusts it | she uses paper mail; it does not cover medical or scam letters |
| Phone camera translation (e.g., Google Lens) | the reader just needs the words | it translates every line but doesn't say *what to do* or set a reminder |

**Where the simple option wins:** for a bill that is on autopay, a plain calendar entry is enough, and our tool adds nothing. We only add value when the letter needs to be understood *and* acted on.

## AI Capability

| Step | Lab capability | Why it fits |
|---|---|---|
| Read the letter photo | **Lab 3: image recognition** | Rosa's input is paper mail; a photo is the lowest-effort way in. |
| Turn it into a fixed record | **Lab 2: structured extraction** | Reminders need exact fields (amount, due date, type). A schema makes every answer the same shape so Python can check it. |
| Explain it in Spanish | **Lab 1: text generation** | A short, plain-language note in her language turns the record into an action she understands. |

**Why these belong in one workflow.** Extraction produces facts that code can **verify** (does the date parse? does the amount match the printed text?). Translation then works **only from those verified fields**, never from the image, so it cannot introduce a new number.

**Facts vs. judgments.** The schema separates **extracted facts** (sender, amount, due date, the exact printed text each came from) from **inferred judgments** (document type, red flags, confidence). Facts are checked against their source text; judgments decide whether a human must look.

**Lab evidence.** TODO: one or two sentences from your own lab results, for example: *"In Lab 2 the model filled every schema field even when the complaint was vague, which is why we added `null` rules and a confidence field."* *"In Lab 1, one line in the system prompt changed the reply language, so we test the Spanish output with code."*

## Workflow

```mermaid
flowchart LR
    A[Photo of letter] -->|image + instruction + schema| B[Gemini API<br/>Lab 3 + Lab 2]
    B -->|JSON record| C[Python validation]
    C --> D{Routing rules}
    D -->|READY| G[Gemini API<br/>Lab 1 summary]
    D -->|AUTOPAY| L[Bill log only]
    D -->|REVIEW| R[Family reviewer<br/>approve / reject]
    R -->|approve| G
    R -->|reject| N[Note: do not pay yet]
    G -->|summary + number check| H[.ics calendar reminders]
    C --> L2[(bill_log.csv)]
```

**What stays local vs. what crosses the API**

| Stays in Colab | Sent to Gemini | Returned |
|---|---|---|
| answer key, validation and routing rules, reviewer decisions, bill log, reminders | Call 1: letter image + system instruction + JSON schema. Call 2: the *validated* fields only | Call 1: JSON matching `BillExtraction`. Call 2: a ≤3-sentence note |

**Request–response, step by step**
1. **Input:** a photo in `bills/` (all synthetic).
2. **API call 1 (`extract`)** sends the image with `system_instruction`, `response_mime_type="application/json"`, `response_schema=BillExtraction` and `temperature=0`. Gemini returns one JSON object.
3. **Validation (Python):** the due date must parse and be within −30/+120 days; the amount must be between $0 and $10,000 and its digits must appear in `amount_text`; a bill must have both amount and date.
4. **Routing (Python):** `REVIEW` if validation failed, confidence is not high, the type is final notice / possible scam / not a bill / unclear, there are red flags, or ≤3 days are left. Otherwise `AUTOPAY` or `READY`.
5. **Human review:** a family member approves or rejects each queued letter (`HUMAN_DECISIONS`).
6. **API call 2 (summary):** the validated fields go to Gemini, which writes a short note in Spanish. Python checks that the amount and date digits appear in it; if not, a fixed template is used.
7. **Output:** `.ics` reminders 7 and 2 days before the due date, plus `bill_log.csv`, `review_queue.csv` and `summaries_for_rosa.md`.

**Screenshots** (TODO: add after your run, saved in `docs/`)
- `docs/01_letters.png`: the letter thumbnails
- `docs/02_review_queue.png`: the review queue table
- `docs/03_summaries.png`: the Spanish notes
- `docs/04_calendar.png`: a reminder opened in Google Calendar

## Edge Case Test

**Elicitation.** We asked Gemini to act as a tester and attack our first instruction (prompt and full output in [`outputs/edge_case_elicitation.md`](outputs/edge_case_elicitation.md)). TODO: list the 1 or 2 suggestions you acted on.

**The failure we chose: a letter that says "THIS IS NOT A BILL."** An insurance *Explanation of Benefits* (`bill_04`) shows "Your Responsibility $35.00". If the tool treats that as a bill, Rosa gets a reminder and may pay the insurer money she doesn't owe it, or pay twice when the clinic later bills her. We also tracked two related traps: the minimum payment vs. the total balance (`bill_06`) and the statement date vs. the due date (`bill_02`).

**What we changed.** `SYSTEM_PROMPT_V2` adds explicit rules: copy only printed facts; use the *payment due* date, never the statement or closing date; put the total balance in `amount_due` and the minimum in `minimum_payment`; set `not_a_bill` when the letter says so; flag gift-card or 48-hour pressure as `possible_scam`; return `null` for placeholders.

**Results** (TODO: paste from `outputs/eval_summary.csv` after **your** run)

| Version | doc_type correct | amount correct | due date correct | bad auto-reminders | sent to human review |
|---|---|---|---|---|---|
| V1 | TODO | TODO | TODO | TODO | TODO |
| V2 | TODO | TODO | TODO | TODO | TODO |

*A bad auto-reminder is a reminder created with no human check for a letter that should not be paid, or with the wrong amount or date.*

**Remaining risk.** TODO: write what still fails after V2, honestly. Possible examples: a scam letter that copies a real company's layout and account number; a blurry phone photo; a real bill misread as "not a bill," which would mean a missed payment.

## Oversight and Tradeoff

**Who controls the system.** Rosa's trusted family member (or a senior-center volunteer) sets it up and is the reviewer. The AI **supports** the decision; it never pays anything and never sets a reminder for a risky letter on its own.

**Review triggers (in code, not left to the AI):**
- any validation failure (bad date, implausible amount, number not found in its printed text)
- confidence below `high`
- doc type `final_notice`, `possible_scam`, `not_a_bill` or `unclear`
- any red flag
- 3 or fewer days until the due date

**Human responsibilities.** The reviewer compares the photo to the extracted fields, approves or rejects, writes a short note, and calls Rosa about final notices and suspected scams.

**Tradeoff.** The mitigation costs reviewer time: TODO of 8 letters went to review in our run. More review means fewer harmful reminders, but also slower answers for Rosa and less independence, which is part of what the tool is meant to give her. A paid human service would be more accurate but is not available weekly to most fixed-income seniors. Sending letter photos to an external AI service also raises privacy questions; a real deployment would need consent, data-retention limits and a paid tier that does not use the data for training.

---

## How to run
1. Open `mail_helper_prototype.ipynb` in Google Colab.
2. Add your key: 🔑 **Secrets** → name `GEMINI_API_KEY` → turn on notebook access. The key is never printed or saved.
3. Set `REPO_URL` in section 2 (or upload `bills.zip` when asked).
4. **Runtime → Run all.** About 37 API calls, about 12 minutes on the free tier. `REFERENCE_DATE` is fixed at 2026-12-01 so reruns give the same days-left values.

## Repository structure
```
mail_helper_prototype.ipynb   prototype with saved outputs
bills/                        8 test letters (7 synthetic + PG&E's public sample page)
outputs/                      bill_log.csv, review_queue.csv, reminders/*.ics, eval_*.csv,
                              raw_responses_v1/v2.jsonl, edge_case_elicitation.md, summaries_for_rosa.md
tools/make_bills.py           regenerates the synthetic letters
docs/                         screenshots for this README
```

## Data and privacy
- `bill_01` to `bill_07` are **synthetic**: every company, person, address and account number is invented (`tools/make_bills.py`).
- `bill_08` is a page from PG&E's publicly posted sample bill, which uses placeholder data. It is included as an edge case (placeholder dates, and only page 4 of 5).
- No API keys, real bills or personal information are in this repo.

## Use of generative AI
TODO: say in your own words which parts were AI-assisted (e.g., first drafts of the notebook code, synthetic letters, README), what you changed, and how you checked it (e.g., ran the notebook, compared the outputs to the answer key, read every reminder file).
