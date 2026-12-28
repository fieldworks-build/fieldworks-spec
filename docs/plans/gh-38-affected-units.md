# Plan: A FINDINGS block says which units are affected

Issue: #38 · Status: done · Accepted: 2026-12-28

## Intent
A FINDINGS block says how bad things are, but not where, so Part IV has the host write an Incident
for all the equipment a Specialist covers, healthy units included. Add an optional line that names
the affected units, record Incidents on those, and have the host tell each Specialist which part of
a question is its own.

fieldworks-core 1.13.0 and waterworks-ai 3.10.0 already do this. The evidence is in fieldworks-core's
`docs/plans/gh-70-own-area-status.md`. The spec states the contract, not what those two happen to do.

## Decisions
1. **A finding that isn't Normal and has no usable units gets no Incident node** (the issue's open
   question). The host logs it. The finding isn't lost: the session log and the incident record in
   the audit trail (Part III) still have it.
2. **Affected units are all units whose own condition isn't Normal**, including one with no live
   reading. They are not only the units at the most severe status. A healthy unit that the analysis
   mentions isn't one.
3. **One list, one status.** The status is the most severe among the listed units. The list doesn't
   say which unit has which status; the key observations do. An Incident carries the finding's
   status, so it can overstate a less affected unit.
4. **Missing and `none` are different.** Missing means the finding doesn't say. A host must not read
   that as "no unit is affected".

## Files that change
`spec/04-agent-layer.md`
- **Cascade, What Cascade does**: new bullet. When a question goes to several Specialists, the host
  tells each one which process area and units are its part, and that its status is about those only,
  whatever the question is about. The operator's question is passed on unchanged. The Historian
  covers no area, so it gets the question alone.
- **FINDINGS**: the template gets one line after `Confidence`, without brackets, because models
  copied them:

  ```text
  Affected units: none | names, separated by commas
  ```

  The text below it says the line is optional, defines an affected unit (decisions 2 and 3), and says
  to use the names or IDs from the topology.
- **Parsing**: new bullet.
  - Names are separated by commas or semicolons. Markdown, square brackets, a trailing period and a
    remark in parentheses are not part of a name. Repeated names count once.
  - `none` or an empty value is an empty list.
  - A Normal verdict has no affected units, whatever the line says and also when it is missing.
  - A missing line never makes the block invalid. If the status isn't Normal, the units are *not
    given*, which differs from an empty list.
  - The parser returns names as written. The host matches them to the topology by name or ID,
    ignoring case, and drops and logs any that aren't units the Specialist covers.
- **Parsing, last paragraph**: the parsed verdict also carries the affected units (FINDINGS).
- **Where verdicts go**:
  - *Equipment and area status*: the status is the area's. If units are given, they carry it and the
    area's other units are Normal. If a status that isn't Normal comes without usable units, a
    display shows it on the whole area and doesn't hide it.
  - *Memory*: the Incident goes to the affected units.

`spec/05-memory-layer.md`
- **The dynamic layer**: "an Incident for each finding that is not Normal" becomes "for each unit
  affected by a finding that is not Normal".
- **The Memory Lifecycle**: "for the equipment that specialist covers" becomes one Incident per
  affected unit, plus decision 1 with its reason: a fault history on a healthy unit misleads every
  later diagnosis that reads it.

No change to the three statuses, the SUMMARY block, the graph schema, `record_incident`, or the
audit trail's incident record (see Other repos).
The version, changelog and implementation status notes belong to the v0.9 release PR.

## Other repos
- fieldworks-core: done in 1.13.0 (fieldworks-build/fieldworks-core#70).
- waterworks-ai: done in 3.10.0 (smslavin/waterworks-ai#141).
- Out of scope, needs its own spec issue (to draft): the audit incident record's `equipment` field.
  Part III says "implicated in the finding", but waterworks-ai fills it from the session's tool calls
  (`session_store.extract_equipment()`), so it lists units that were read. Its `query_by_equipment`
  finds sessions by that field, so changing it to affected units would change what operators find.
- fieldworks-core, to check during the build: its prompt says to name units "that the anomaly or
  fault is on", which doesn't mention a unit with no live reading. If a test shows such units are
  left out, draft an issue.
- fieldworks-adapters, fieldworks-examples: none.

## Order of work
1. Part III: template and definition, then Parsing, then Where verdicts go, then the Cascade
   bullet.
2. Part IV: both passages.
3. Search all Parts for text that still ties an Incident or a unit's status to everything a
   Specialist covers.
4. `scripts/verify.sh` after each step. Read the changed PDF pages. Review against `REVIEW.md`.
5. The core check under Other repos, then a draft PR with `Closes #38`.

## Risks
- **A real fault leaves no Incident** when a model omits the line. Accepted in decision 1: a missing
  entry can be found in the session log, a false one can't be told from a true one.
- **An older parser reads the new line.** It is neither a known field nor a bullet, so a v0.8 parser
  ends the block there. Status and confidence survive, the key observations don't. The release PR's
  changelog says to upgrade the parser before the prompt.
- **Some v0.8 hosts stop conforming.** Agents and blocks stay valid, but a host that records
  Incidents on all covered equipment, or sends several Specialists the bare question, doesn't conform
  to v0.9. The v0.x policy allows this in a minor release if the changelog says so.
- **"The other units are Normal" could hide a problem** if a model lists only the worst unit.
  Decision 2 asks for every unit that isn't Normal, and the key observations name the rest.

## Rejected alternatives
- **Fall back to all covered equipment, or to units the text names, when the line is missing**: this
  is the problem the issue describes. In 18 fault answers, the text also named 42 healthy units.
- **Make the line required**: existing agents and stored blocks would become invalid, and a missing
  line would trigger the missing-verdict retry.
- **List only units at the most severe status**: a unit with a lesser anomaly would then show as
  Normal and get no Incident.
- **A status per unit**: more exact, but a larger contract and a longer block. It can be added later.
- **Put the Specialist's part of the question in its system prompt**: the spec requires that the
  Specialist is told, not where. The status note can say that smaller models follow it only next to
  the question.

## Proof
- `scripts/verify.sh` ends with `VERIFY OK`.
- The PDF pages for FINDINGS, Parsing, Where verdicts go and The Memory Lifecycle read correctly.
- fieldworks-core 1.13.0's `parse()` gives the result the new text requires for: one unit, several,
  bold, brackets, a remark in parentheses, a repeated name, `none`, an empty value, a missing line,
  and a Normal verdict that lists units.
- `git grep -n "specialist covers" spec/` finds no text that puts an Incident on every covered unit.

## Changes during build
- A unit whose own readings are abnormal is listed even if the cause is elsewhere. Decision 2 implies
  it, but core's prompt excludes units that "only feel its effects", so the text says it outright.
- The Historian covers no units, so its findings write no Incident. waterworks-ai does this already.
- For an affected unit, the finding's status is an upper limit. Without that, a silent unit listed
  beside a faulted one would be `Fault Detected`, which Old readings forbids.
- The two follow-ups are filed: #39 (the incident record's `equipment` field) and
  fieldworks-build/fieldworks-core#73 (units with no live reading, and the "effects" wording). The
  core check moved from this build to that issue.
