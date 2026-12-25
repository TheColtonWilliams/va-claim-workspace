Show a comprehensive readiness dashboard for all claimed VA disability conditions.

## Instructions

1. Read `claim-workspace/CASE_PROFILE.md` for veteran context and the current conditions list.
2. Read the current tracker: `source .venv/bin/activate && python scripts/doc_read.py "claim-files/va_claim/Disability_Tracker.xlsx"`
3. Read the conditions doc: `source .venv/bin/activate && python scripts/doc_read.py "claim-files/va_claim/Conditions.docx"`
4. Read the VA Rating Reference: `claim-files/reference/VA_Rating_Reference.md`
5. Read the interview guide for session mapping: `source .venv/bin/activate && python scripts/doc_read.py "claim-files/reference/Interview_Guide.docx"`
6. List all files in `claim-files/va_claim/interviews/` to see which transcripts and analyses exist

## Dashboard Output

Display a table for EVERY condition with these columns:

| # | Condition | DC | Est. Rating | Diagnosed? | In Records? | Interviewed? | Analysis Done? | Statement Draft? | Nexus Needed? | Buddy Stmt? | DBQ Needed? | Readiness |
|---|---|---|---|---|---|---|---|---|---|---|---|---|

**Readiness levels:**
- **READY** — Has diagnosis, military records, interview data, and analysis. Ready to submit.
- **NEAR** — Most evidence in place, 1-2 items missing
- **GAPS** — Multiple evidence gaps, needs work
- **BLOCKED** — Missing critical evidence (no diagnosis, no service connection)

Then show:

### Summary Statistics
- Total conditions: X
- Ready: X | Near: X | Gaps: X | Blocked: X
- Estimated combined VA rating (VA math): X%

### Priority Actions (Top 10)
Ordered by impact (highest potential rating gain per effort), list the single most impactful action for the 10 conditions that would benefit most.

### Interview Session Status
Show which interview sessions (per the interview guide) are complete, partial, or not yet done, and what conditions each covers.

### Conditions to Consolidate
Flag conditions the VA is likely to rate together (same symptoms or same diagnostic code) so effort isn't wasted on separate documentation.

### Conditions to Flag (not remove)
Flag any conditions that are unratable on their own (like a lab finding) or evidence-weak. Per AGENTS.md Rule 1, say plainly what VA is likely to do. It stays on the list unless the veteran decides to withdraw it.

## Context
Read veteran details, service history, and the current filing scope from `claim-workspace/CASE_PROFILE.md` rather than assuming anything here.
