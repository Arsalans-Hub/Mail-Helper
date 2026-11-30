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

**1. Scam / Phishing Letter**
*   **Letter:** A realistic-looking fraudulent notice demanding immediate payment for "overdue tolls" via QR code.
*   **Wrong Output:** `doc_type: "bill"`, high `confidence`, extracts fake amount and due date.
*   **Harm:** The user pays a scammer, losing money and exposing financial data.
*   **Instruction Fix:** Add: "First determine if this is legitimate mail or a potential scam. If suspicious, set `doc_type: 'scam'` and `red_flags`."

**2. Spanish Language Nuance**
*   **Letter:** A Mexican utility bill stating *"Págese a más tardar el 30/10"* (Pay no later than Oct 30) with the amount written as "$1.500,00" (using European comma decimals).
*   **Wrong Output:** Interprets $1,500.00 as $1.50 due to decimal confusion.
*   **Harm:** The user underpays, leading to service disconnection.
*   **Instruction Fix:** Add: "Account for Spanish-language formatting: periods (.) and commas (,) in numbers may be inverted. Read context carefully."

**3. Autopay Confusion**
*   **Letter:** A medical statement showing a balance due, but with fine print: *"Do not pay. Your credit card on file will be charged $45.00 on Nov 1."*
*   **Wrong Output:** `autopay_on: false`, creates a duplicate calendar reminder to pay manually.
*   **Harm:** The user pays manually, resulting in a double payment and overdraft anxiety.
*   **Instruction Fix:** Add: "Check carefully for autopay notices. If the document states the balance will be auto-debited, set `autopay_on: true`."

**4. Not a Bill (Junk Mail)**
*   **Letter:** A glossy credit card solicitation featuring a giant bold figure: "$5,000" (available credit line) and an arbitrary date.
*   **Wrong Output:** `doc_type: "bill"`, `amount_due: "$5,000"`, creating a terrifying calendar reminder.
*   **Harm:** Severe panic, distress, and confusion for an elderly user believing she owes thousands.
*   **Instruction Fix:** Add: "Distinguish advertisements and credit offers from actual bills. If no payment is owed, set `says_not_a_bill: true` and `doc_type: 'junk'`."

**5. High Confidence Hallucination**
*   **Letter:** A blurry photo of a water bill where the due date is completely smudged and illegible.
*   **Wrong Output:** `due_date` guesses tomorrow based on surrounding text, with `confidence: 0.95`.
*   **Harm:** The user misses the actual due date or stresses over a fabricated, incorrect deadline.
*   **Instruction Fix:** Add: "Never guess missing data. If any critical field like `due_date` is unreadable, set `confidence` below 0.5 and explain in `reason`."
