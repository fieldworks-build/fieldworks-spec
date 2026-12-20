# Plan: Parsing rules for streamed blocks, status qualifiers and nested bullets

Issue: #25 · Status: done · Accepted: 2026-12-20

## Intent
Part III's Verdict Blocks "Parsing" rules let a parser report verdicts hosts can't use:
- a streamed block counts as closed when a chunk ends at a newline;
- a free-text status passes through;
- nested bullets come back as points.

fieldworks-core 1.8.0 fixed all three (fieldworks-core#52, #53). This change writes the corrected rules into the spec, and makes FINDINGS and SUMMARY say the block is a short summary with the analysis outside it.

## Files that change
`spec/04-agent-layer.md`, Verdict Blocks section only. The new wording, so the build follows this plan:

- **FINDINGS**, after "`Key observations` is optional.", add: "`Status` is exactly one of the three values. Key observations are a few one-line bullets, three to five, with no sub-bullets." Extend "The block comes last, after the reasoning and evidence it summarizes." with: "It is a summary of the analysis, not a place for it."
- **SUMMARY**, after "`Key points` is optional.", add the same `Status` and bullet sentences. Extend the "The block comes first…" sentence: per-area detail goes after the block, never inside it.
- **Parsing**, field-lines bullet: replace "Any other blank line, or a line that is neither a field nor a bullet, ends the block." with:

  > A line indented deeper than the list's first bullet belongs to the bullet above it. A nested bullet is part of the block but not a point; wrapped text continues its bullet. Any other blank line, or an unindented line that is neither a field nor a bullet, ends the block.

- **Parsing**, streaming bullet: replace with:

  > While a response is still streaming, a block counts only once a complete line after it closes it, so a half-written list is never reported. The line still being written never closes a block, and a blank line before the bullet list waits for the line after it, which may begin the list. At the end of the response, the end of the text closes it too.

- **Parsing**, status bullet: replace "A status matches its canonical spelling case-insensitively, ignoring a trailing period. Any other value is unknown." with:

  > A status matches its canonical spelling case-insensitively, ignoring markdown bold and a trailing period. Text after a recognized status, such as `Normal (recovered from an earlier fault episode)`, is a qualifier: the status is `Normal`, and the qualifier is not part of it. A block whose status is any other value is not a verdict.

- **Parsing**, the closing paragraph ("The parsed verdict carries…"): add "any qualifier written after the status". Say "the top-level bullet points".
- **A missing verdict**: "ends without a FINDINGS block" becomes "ends without a valid FINDINGS block: none, one missing a required field, or one whose status is not one of the three". Then the host's single retry covers a free-text status too.

No other section changes. The Status section already says "a status outside these three is unknown", and the incident record's `status` is already the verdict's status in lowercase. Both still hold, and the status is now always canonical.

## Other repos
- **fieldworks-core:** done. 1.8.0 (fieldworks-core#52, #53, PR #55; released 2026-12-20) implements these rules: `status_note` holds the qualifier.
- **waterworks-ai:** smslavin/waterworks-ai#117 bumps to 1.8.0 and checks its missing-FINDINGS retry against the "valid FINDINGS block" wording.
- **fieldworks-examples, fieldworks-adapters:** none.

## Order of work
1. Branch `spec/verdict-parsing` (the issue names it).
2. Make the edits above. Run `scripts/verify.sh`.
3. Open `build/FieldWorks_Framework_Specification_vdev.pdf` at Verdict Blocks and read the changed bullets: the quoted status example and the code spans.
4. Review against REVIEW.md: consistency with the Status section, the incident record table, Part V's `diagnose_plant`, and core 1.8.0's behavior.

## Risks
- **Version.** The parsing behavior changes: a qualified status that used to be unknown is now Normal/Anomaly/Fault, and a parser following the old streaming rule reports blocks earlier than the new one allows. Under `01-versioning.md`'s v0.x policy that ships as a minor release (v0.6), and the release PR's changelog says so. This content PR leaves the version, changelog and implementation status note alone, per CLAUDE.md. The note still says "as of 1.5.0"; the release PR updates it to 1.8.0.
- **Naming core's field.** Naming `status_note` would tie the spec to one implementation's output shape. The spec already lists the parsed verdict's contents without key names, so it describes the qualifier the same way. That answers the issue's open question.
- **The "valid FINDINGS block" wording** widens when the host retries. Hosts that retry only when the header is missing would be out of step. In waterworks-ai, the retry already runs whenever `parse()` returns None, so it conforms once it is on 1.8.0. #117 checks it.

## Rejected alternatives
- **Name `status_note` as a required output field:** see Risks. It's an implementation's API, not part of the contract.
- **Put the 3–5 bullet guidance in the Parsing rules as a limit:** a parser that rejects a 6-point block would turn a style problem into a missing verdict. It stays guidance for the agent (FINDINGS/SUMMARY), and hosts decide what to display.
- **Bump to v0.6 in this PR:** CLAUDE.md keeps content and release PRs separate.

## Proof
- `scripts/verify.sh` ends with `VERIFY OK` (links resolve, PDF builds).
- The PDF's Verdict Blocks pages read correctly, checked by opening the built file.
- Each changed rule matches a fieldworks-core 1.8.0 test: `test_stream_cut_never_closes_a_block`, `test_stream_overview_only_summary_waits_for_the_line_after_the_blank`, `test_status_with_a_qualifier_keeps_the_status_and_the_note`, `test_unknown_status_is_not_a_verdict`, `test_nested_bullets_stay_in_the_block_but_are_not_points` and `test_wrapped_bullet_text_is_not_a_point`. The PR lists them.

## Changes during build
- The wording went in as planned. `scripts/verify.sh`: links OK, PDF built, `VERIFY OK`.
- The PDF check used pypdfium2 (via `uv run --with pypdfium2`) to render pages 54–55, Verdict Blocks through "Where verdicts go", because poppler isn't installed. The changed bullets and inline code spans render cleanly.
- fieldworks-core 1.8.0 was published to PyPI on 2026-12-20, before this build, so the release PR's status note can name it.
