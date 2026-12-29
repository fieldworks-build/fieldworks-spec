# Plan: Accept a verdict under a markdown heading or with blank lines between fields

Issue: #44 · Status: done · Accepted: 2026-12-29

## Intent
Part III's parsing rules refuse two complete forms that Haiku 4.5 wrote in 9 of 1,091 test answers: a header written as a markdown heading, and a blank line after the header or a field. The host must then ask again, and if that fails the Specialist's status is unknown. The rules should accept both forms and say exactly where a blank line may come, so that conformant parsers agree.

## Files that change
`spec/04-agent-layer.md`, Verdict Blocks → Parsing only. Three bullets change. The new wording:

- **Block start** (first bullet), replace with:

  > A block starts at a line holding only `FINDINGS:` or `SUMMARY:`. That line may be a markdown heading: one to six `#`, then a space, as in `## FINDINGS:`. Labels are case-insensitive and may be wrapped in markdown bold (`**Status:**`).

- **Fields and blank lines** (second bullet), replace with two bullets. The text on nested bullets and wrapped text doesn't change:

  > Field lines follow the header, then the bullet list, which starts at its label, `Key observations:` or `Key points:`. A line indented deeper than the list's first bullet belongs to the bullet above it: a nested bullet is part of the block but not a point, and wrapped text continues its bullet. An unindented line that is neither a field nor a bullet ends the block.

  > Until the list starts, one blank line may come before a field line or before the list's label. The field must belong to that kind of block, and the block must not have it yet. Any other blank line ends the block, including a second one in a row and one after the list's label.

- **Streaming** (fifth bullet), replace its second sentence with:

  > The line still being written never closes a block, and a blank line before the list's label waits for the line after it, which may continue the block.

The templates, the Status section and "A missing verdict" don't change. The version, changelog, compatibility table and implementation status note wait for the release PR, per CLAUDE.md.

## Decisions
- **A v0.9 parser that refuses these forms must change.** This answers the issue's open question. If accepting them were optional, two conformant parsers could still disagree on the same answer, which is the problem the issue reports.
- **A blank line between the list's label and its first bullet still ends the block.** The issue and v0.9 both say a blank line may come before "the bullet list", which can be read either way. fieldworks-core 1.13.1 reads it as before the label. With the blank line after the label, it returns a valid verdict without the points. The form appears in none of the 392 answers stored by the two waterworks plants, so the plan writes down what core does.

## Other repos
- **fieldworks-core:** none. 1.13.1 implements these rules (fieldworks-build/fieldworks-core#74, PR #76).
- **waterworks-ai:** none. 3.11.1 runs chat-ui on core 1.13.1.
- **fieldworks-adapters, fieldworks-examples:** none.

## Order of work
1. Branch `spec/verdict-heading-blank-lines`; commit this plan as accepted.
2. Make the edits above. Run `scripts/verify.sh`.
3. Render the PDF's Parsing pages and read the changed bullets.
4. Run the examples in Proof against core 1.13.1.
5. Review against REVIEW.md and open a draft PR with `Closes #44`.

## Risks
- **Some answers parse differently.** Every block that is valid today stays valid, with the same status and confidence. Two results can change:
  - An `Affected units` line after a blank line used to fall outside the block, so the units were *not given*. Now they count, along with the key observations after them.
  - The last complete block is the verdict, so a later block that was refused before can now replace an earlier one.

  Both are what the agent wrote. The PR names them so that the release changelog can too.
- **Version.** Strict v0.9 parsers stop conforming. Under the v0.x policy that ships as a minor release, v0.10, and its changelog says so, as v0.6 and v0.9 did.
- **Prose taken for a field.** After a blank line, a line such as `Confidence: 0.2 for the pump alone` could be read into a finished block. The "must not have it yet" condition prevents that for required fields. A FINDINGS block without `Affected units` can still pick up such a line if it comes right after the blank.

## Rejected alternatives
- **Say a parser *may* accept these forms:** see Decisions.
- **Allow a blank line after the list's label too:** more lenient, and it would keep points that are now dropped. It needs a core change and release first, for a form not seen in the stored answers. The status and affected units survive without it. It can be added later without making a valid block invalid.
- **Allow any number of blank lines:** a block would then run on into the prose after it more easily, and the test answers didn't need it.
- **Ask agents more firmly for the plain form:** the templates already show it, and these answers came anyway.

## Proof
- `scripts/verify.sh` ends with `VERIFY OK` (links resolve, PDF builds).
- The PDF's Parsing pages read correctly, checked by rendering them (`uv run --with pypdfium2`).
- Each changed rule matches a passing test in core's `tests/test_verdict.py`: `test_a_complete_block_parses_however_it_is_spaced`, `test_a_summary_under_a_heading_leaves_the_rest_of_the_answer`, `test_what_still_is_not_a_block`, `test_a_blank_line_ends_a_block_that_has_the_next_field`, `test_a_summary_does_not_take_a_findings_field_after_a_blank_line` and `test_a_spaced_block_is_not_reported_while_it_streams`.
- No core test covers a blank line after the list's label, so a one-off run against 1.13.1 shows it: the verdict is valid and has no points. The PR gives the output.

## Changes during build
- Added "Until the list starts" to the blank-line rule. Without it, the rule also allowed a blank line before a missing field after the bullets, where core 1.13.1 ends the block.
- `scripts/verify.sh`: links OK, PDF built, `VERIFY OK`. PDF pages 57–58 render cleanly. All 79 tests in core's `tests/test_verdict.py` pass at v1.13.1.
