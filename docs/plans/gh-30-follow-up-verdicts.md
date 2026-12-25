# Plan: Say when a follow-up turn carries a verdict block

Issue: #30 · Status: done · Accepted: 2026-12-25

## Intent
Part III says a conversational follow-up carries no SUMMARY but gives no rule for FINDINGS,
so every follow-up must end in a full block or trigger the host's retry. State the rule for
both blocks. Decided in fieldworks-core#51, whose accepted plan names this change.

## Files that change
`spec/04-agent-layer.md`, Verdict Blocks only:
- New subsection **Follow-up turns** after SUMMARY: a follow-up answers the question; it
  carries a block only when the status it finds differs from the one last reported, or when
  the operator asks for a new diagnosis or overview; a turn without a block leaves the last
  reported status in place, and the host never infers a status from its prose.
- **FINDINGS**: a pointer from "ends its response with" to that exception.
- **SUMMARY**: its last sentence points there instead of stating half the rule.
- **A missing verdict**: a follow-up turn without a block is not a missing verdict.

## Other repos
- fieldworks-core#51: `FOLLOW_UP_INSTRUCTION`, in 1.9.0.
- waterworks-ai#120: sends it on follow-up turns.
- fieldworks-examples, fieldworks-adapters: none.

## Order of work
1. The edits above, then `scripts/verify.sh`.
2. Read the built PDF pages; review against `REVIEW.md`.

## Risks
- **A Specialist treats a dispatch as a follow-up and skips FINDINGS.** The text says a
  Specialist dispatched for a diagnosis is never on a follow-up turn.
- **A skipped block hides a changed status.** The rule makes a changed status one of the two
  cases that must carry a block.
- **Version**: additive, so v0.7. The release PR handles the version, changelog and status note.

## Rejected alternatives
- **A block on every turn**: contradicts the existing SUMMARY rule and re-diagnoses on every question.

## Proof
- `scripts/verify.sh` ends with `VERIFY OK`.
- The PDF's Verdict Blocks pages read correctly.

## Changes during build
- Rendered and read PDF pages 53–54: the new subsection and its bullets are clean.
