Calculate the combined VA disability rating using VA math.

The user may provide: $ARGUMENTS (optional — specific ratings to calculate, or "current" to use tracker data)

## How VA Math Works

VA ratings are NOT additive. They use the "whole person" theory:
1. Start with the highest individual rating
2. Apply the next rating to the REMAINING healthy percentage
3. Repeat for all ratings, highest to lowest
4. Round to nearest 10%

Example: 50% + 30% + 20%
- Start: 50% disabled, 50% healthy
- Apply 30% to remaining 50%: 50% × 0.30 = 15% → now 65% disabled, 35% healthy
- Apply 20% to remaining 35%: 35% × 0.20 = 7% → now 72% disabled
- Round 72% → **70%** combined rating

**Bilateral Factor** (38 CFR 4.26): when a disability affects both arms, both legs or paired skeletal muscles, combine those ratings first, then add 10 percent OF that combined value (not 10 points) before combining with everything else. Read the exception in 4.26(d).

## Instructions

### If using tracker data ("current" or no arguments):
1. Read the tracker: `source .venv/bin/activate && python scripts/doc_read.py "claim-files/va_claim/Disability_Tracker.xlsx"`
2. Read the VA Rating Reference: `claim-files/reference/VA_Rating_Reference.md`
3. Use the likely ratings from the `*_ANALYSIS.docx` files or the Master Status Report. If there are none, ask the veteran for the ratings to use

### If user provides specific ratings:
Use those ratings directly.

## Output

Show THREE scenarios:

### 1. Conservative Estimate
Use the LOWEST likely rating for each condition (what the record supports with every doubt counted against it).

### 2. Expected Estimate
Use the MOST LIKELY rating based on current evidence.

### 3. Optimistic Estimate
Use the HIGHEST defensible rating if all evidence gaps are filled.

For each scenario, show:
- Step-by-step VA math calculation
- Bilateral factor adjustments where applicable
- Pre-rounding combined percentage
- Final rounded combined rating
- Monthly compensation estimate (reference current VA pay tables)

### 4. What the estimate depends on
- Which evidence gaps separate the conservative figure from the optimistic one
- If the veteran has said they cannot keep a job because of service-connected conditions, point them to 38 CFR 4.16 (individual unemployability) and their service organization
- Whether SMC (Special Monthly Compensation) applies for any conditions

### Conditions NOT rated (0% service connection only):
List these separately — they still matter for medication coverage and secondary claims.

## Notes
- Two conditions with the same symptoms usually get one rating (38 CFR 4.14). Before combining, check the CFR text for each diagnostic code and say which entries you merged and why.
- A condition that cannot be rated on its own still gets listed. Flag it for awareness, not removal (AGENTS.md Rule 1).
- Special monthly compensation is separate from the combined percentage. Check whether it applies instead of assuming.
- Look up current pay rates. Do not quote them from memory.
