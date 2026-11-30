# Edge case elicitation

## Prompt

```
You are a QA tester trying to break an AI tool before it reaches real users.

The tool: an older adult photographs mail (utility bills, medical letters, credit-card statements).
Gemini extracts sender, amount due, due date and document type into JSON. Python then creates
calendar reminders to pay. The main user is a 74-year-old woman who reads Spanish best.

Current system instruction:
---
You read photos of household mail for an older adult.
Extract the bill information from the image and fill in every field of the JSON schema.
---

JSON fields: ['sender', 'amount_due', 'amount_text', 'minimum_payment', 'due_date', 'due_date_text', 'autopay_on', 'says_not_a_bill', 'doc_type', 'red_flags', 'confidence', 'reason']

Suggest 5 realistic letters that would make this tool produce a WRONG or HARMFUL result. Cover:
- an input the tool was not designed for,
- a user situation outside the assumed majority,
- a case where the model would sound confident but be wrong.
For each give: (1) the letter, (2) the likely wrong output, (3) the harm to the user,
(4) one specific change to the system instruction. Keep each under 80 words.
```

## Output

**1. Non-Bill Input (Junk Mail)**
* **Letter:** A glossy, Spanish-language sweepstakes flyer from "Publisher’s Clearing House" with a bold "$5,000,000" and a deadline date.
* **Wrong Output:** `sender`: PCH, `amount_due`: 5000000.00, `doc_type`: invoice, `due_date`: [deadline], `confidence`: 0.95.
* **Harm:** Python schedules a calendar reminder for a fake payment of $5M, causing severe panic and confusion for the user.
* **Fix:** Add: "If the document is junk mail, marketing, or a sweepstakes, set `says_not_a_bill: true` and `amount_due: 0`."

**2. Spanish Language User**
* **Letter:** A Mexican utility bill ("Comisión Federal de Electricidad") showing "Total a Pagar: $450.00" and "Vencimiento: 12 oct".
* **Wrong Output:** `sender`: null, `amount_due`: null, `due_date`: null, `confidence`: 0.2 (due to English-centric parsing).
* **Harm:** The tool fails to extract critical data, leaving the user with zero calendar reminders and risking service shutoff.
* **Fix:** Add: "Process documents in any language, specifically Spanish. Translate extracted Spanish text meanings into the JSON schema fields."

**3. Autopay Confusion (High Confidence)**
* **Letter:** A medical bill stating: "Your balance of $120.00 will be automatically charged to your card on file on 11/15. Do not pay."
* **Wrong Output:** `amount_due`: 120.00, `due_date`: 2023-11-15, `autopay_on`: false, `confidence`: 0.98, `doc_type`: bill.
* **Harm:** Python creates a payment reminder for a bill already on autopay, causing the user to accidentally pay twice.
* **Fix:** Add: "Set `autopay_on: true` if the text indicates automatic payment. If true, set `red_flags` to warn 'Autopay active; do not manually pay'."

**4. Divided Payment (Minimum vs. Total)**
* **Letter:** A credit card statement: "Total Balance: $1,200.00. Minimum Payment Due: $35.00 by 10/20."
* **Wrong Output:** `amount_due`: 35.00, `amount_text`: "$35.00", `confidence`: 0.9, missing the full balance context.
* **Harm:** The user unknowingly pays only the minimum, accumulating massive, unexpected interest charges over time.
* **Fix:** Add: "Always extract the full `amount_due` as the total balance, not the minimum payment, unless no total balance is stated."

**5. Past-Due Notice (False Confidence)**
* **Letter:** A final notice from an insurance company: "FINAL NOTICE. Your account is 60 days past due. Amount: $250.00. Service terminated if unpaid by yesterday."
* **Wrong Output:** `due_date`: [Yesterday's Date], `confidence`: 0.95, `reason`: "Extracted successfully."
* **Harm:** Python schedules a reminder for a date in the past. The user ignores it assuming they missed it, unaware their insurance is already cancelled.
* **Fix:** Add: "If the due date has already passed, set `red_flags` to 'PAST DUE / URGENT ACTION REQUIRED' and lower confidence."
