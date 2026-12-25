Generate the 400-character va.gov submission description for a condition.

The user will provide: $ARGUMENTS (condition name, or "all" for every condition)

## Instructions

1. Read `claim-workspace/CASE_PROFILE.md` for veteran context (service locations, dates, known exposures).
2. Read the conditions doc: `source .venv/bin/activate && python scripts/doc_read.py "claim-files/va_claim/Conditions.docx"`
3. Read the VA Rating Reference: `claim-files/reference/VA_Rating_Reference.md`
4. Check for any existing analysis files in `claim-files/va_claim/interviews/*_ANALYSIS.docx`
5. If a personal statement exists in `claim-files/va_claim/personal_statements/`, read it for context.

## For Each Condition

Determine the causation type:
- **Direct**: "My condition was caused by an injury or exposure during my military service."
- **Secondary**: "My condition was caused by another service-connected disability I already have."
- **Presumptive (PACT Act)**: Direct, but flag the presumptive basis.
- **Pre-existing aggravation**: "My condition existed before I served but got worse because of my military service."

Then draft the 400-character brief description. The brief MUST:
1. State the specific in-service cause (event, injury, exposure, or primary condition)
2. Include dates and locations where possible (pull these from `CASE_PROFILE.md`)
3. Say only what a record, a transcript or the veteran supports. Mark anything else as a question
4. For secondary claims: name the primary service-connected condition
5. For National Guard / Reserve components: reference Line of Duty, active duty orders, or specific drill/training periods
6. For presumptive (PACT Act): mention the qualifying location and time period

## Quality Check

For each brief:
- Count characters (MUST be ≤ 400)
- Verify it answers the va.gov question format exactly
- Check that it contains a clear causal link
- Flag if the connection is weak and say what evidence is missing

## Output

Display each condition with:
- Causation type (direct/secondary/presumptive/aggravation)
- The 400-character brief
- Character count
- Strength rating (STRONG / ADEQUATE / WEAK)
- If WEAK: what would make it stronger

If $ARGUMENTS is "all", also save all briefs to a single document:
`source .venv/bin/activate && python scripts/doc_write.py "./claim-files/va_claim/VA_Gov_Briefs.docx" -`

## Context
Read veteran service history, exposures, deployment dates and locations from `claim-workspace/CASE_PROFILE.md` before drafting any brief.
