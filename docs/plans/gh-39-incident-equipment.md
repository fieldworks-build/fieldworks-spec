# Plan: Say which units an incident record's equipment field lists

Issue: #39 · Status: done · Accepted: 2026-12-28

## Intent
Part III says an incident record's `equipment` lists units "implicated in the finding", which can mean
the units a session looked at or the ones it found a problem on. Give each meaning its own field, so
an auditor can tell them apart and two implementations can't disagree.

## What the records hold today
waterworks-ai 3.10.0 is the only implementation. It fills `equipment` with unit names found in the
session's tool call arguments, whatever the finding was. That is neither meaning, reliably:

| Local database | Records that aren't Normal | `equipment` empty |
|---|---|---|
| waterworks-ai | 303 | 99 |
| waterworks-eastside | 67 | 65 |

A tool call that reads a whole topic tree names no unit, so the session is missing when someone
searches by unit, even if it found a fault there.

## Decisions
1. **`equipment` lists the units the session examined, and always includes the affected ones.**
   Examined means the session read the unit's current values or its history, by any call, including
   one that reads many units at once. The field stays optional, and empty means none is known.
2. **A new optional field, `affected_units`, lists the units the session found a problem on**: the
   usable affected units (Verdict Blocks) of all the session's findings that aren't Normal, each once.
   It has the same format as `equipment`.
3. **A record without `affected_units` doesn't say which units were affected.** It is left out when
   no such finding gave usable units, and every older record lacks it. A reader must not take that,
   or a unit's absence from the list, as proof that a unit was healthy: one finding of several may not
   have named its units.
4. **Old records aren't rewritten.** They are an audit trail.

## Files that change
`spec/04-agent-layer.md`
- **The incident record**: the `equipment` row (decision 1), a new `affected_units` row after it
  (decisions 2 and 3), `affected_units` in the JSON example with two of its four units, and one
  sentence below the example on reading a record without the field. The intro's "on which equipment"
  stays true. Fix its typo, "pars".
- **Where verdicts go, Incident record**: add that the usable affected units go into
  `affected_units`.

The version, changelog and status notes belong to the v0.9 release PR, with #38.

## Other repos
- waterworks-ai: new issue, to draft after acceptance. Add an `affected_units` column, fill it from
  the findings, add those units to `equipment`, count units covered by a whole-tree read, and let
  audit-mcp filter by affected unit. It also writes unit names where the spec asks for instance IDs.
  It doesn't block v0.9: the status note says what 3.10.0 does.
- fieldworks-core: none. `parse()` already returns the units; core writes no incident record.
- fieldworks-adapters, fieldworks-examples: none.

## Order of work
1. The two rows, the example and the sentence below it, then Where verdicts go.
2. `scripts/verify.sh`, read the table's PDF pages, review against `REVIEW.md`.
3. Draft PR with `Closes #39`, based on main. After the merge, the v0.9 release PR.

## Risks
- **A v0.8 host that read "implicated" as "affected"** now has an `equipment` that is too short. None
  is known. The changelog says the meaning is settled, not only extended.
- **Partial lists look complete.** Decision 3 says they may not be; the session log has the findings.
- **waterworks-ai doesn't conform to the new `equipment` rule at release.** The status note says so.

## Rejected alternatives
- **`equipment` means affected, with a new field for examined units**: closer to the old wording, but
  every existing record would then say that units merely read were at fault.
- **`equipment` means affected, and nothing lists examined units**: simplest, but finding each session
  that looked at a unit would mean searching the full logs.
- **A status per unit in the record**: a FINDINGS block doesn't carry one (#38).

## Proof
- `scripts/verify.sh` ends with `VERIFY OK`.
- The incident record table and example read correctly in the PDF.
- The text gives one answer for each case: one affected unit among several read; two findings, only
  one with units; a finding without units; a whole-tree read that finds a fault; an older record.

## Changes during build
- The definition of an examined unit is below the example, not in the `equipment` row: the longer row
  split across two PDF pages.
