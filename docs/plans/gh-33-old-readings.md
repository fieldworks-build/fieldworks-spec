# Plan: Say what an agent does with an old reading

Issue: #33 · Status: done · Accepted: 2026-12-25

## Intent
Part III doesn't say what an agent does when a unit's only readings are old, and `uncertain`
covers both an old value and a live, doubtful one. Add an optional field that tells them
apart, and say how a Specialist and Cascade treat each.

## Files that change
`spec/02-protocol-layer.md`
- **The VQT Response Envelope**: new optional field `stale` (boolean), outside the required five.
  - `true`: the value was not received from the source during this read, for example an MQTT
    retained message or a cached value.
  - `false`: the adapter knows the value is current.
  - absent: the adapter can't tell.
  - `stale: true` goes with quality `uncertain` or `bad`, never `good`.
  - A stale value's `timestamp` may be the time the adapter received it, so a recent timestamp
    doesn't make it current.
  - Anything that stores readings must not record a stale one as a new sample.
  - `uncertain` keeps both meanings.
- **`browse` / `scan`**: an entry that carries a value may carry `stale`, with the same meaning.

`spec/03-plant-layer.md`
- **Explicit missing attribute handling**: one bullet pointing to the Part III rule.

`spec/04-agent-layer.md`
- **Specialist**: new subsection **Old readings**.

  | Reading | What the Specialist does |
  |:---|:---|
  | `stale: true` | Reports it as the last known value. Never as current, and it never decides a status. |
  | `uncertain`, `stale: false` | Uses it, and says the quality is uncertain. It may be a fault in progress. |
  | `uncertain`, no `stale` | Says it may be old. It doesn't decide a status alone. |

  - A unit with no live reading is `Anomaly Detected`, never `Normal` or `Fault Detected`.
    Confidence should be 0.3 or lower. The first key observation says there is no live reading.
  - A unit with some live readings is judged on those, and the missing signals are named.
- **Cascade**: a fault found only in data that has stopped, including one from the Historian,
  is history and not the current status. A live fault elsewhere still sets the overall status.
- **Verdict Blocks, Status**: `Anomaly Detected` also covers a unit with no live reading. This
  is a verdict, so it differs from *unknown*, which means no valid verdict.

## Other repos
- fieldworks-core#58: prompt rule and notes for Specialists and Cascade. An optional
  conformance check that `stale`, when present, is a boolean and never `true` with `good`.
- fieldworks-adapters: new issue, drafted for approval once this plan is accepted. Add `stale`
  to the VQT and to scan entries; mqtt-mcp sets it and keeps `retain`.
- waterworks-ai: later, replace its own text with core's. No issue until core ships.
- fieldworks-examples: none.

## Order of work
1. Part I edits, then the Part II pointer, then Part III. Run `scripts/verify.sh` after each.
2. Read the built PDF pages with the new table; review against `REVIEW.md`.
3. Draft PR with `Closes #33`.

## Risks
- **A healthy device that publishes only on change looks silent** and reads `Anomaly Detected`.
  The text names this limit. The low confidence and first observation tell the operator why.
- **More incident records**: any verdict that isn't Normal produces one, so a silent unit does
  too. This is intended: lost data is worth recording.
- **An adapter claims `stale: false` without knowing.** The text says to omit the field then.
- **Version**: the field is optional and no format changes, so this is additive, for v0.8. The
  release PR handles the version, changelog and status note.

## Rejected alternatives
- **Narrow `uncertain` to one meaning**: adapters already use it for both.
- **A fourth quality or status**: breaks every parser and conformant adapter.
- **Judge age from `timestamp`**: MQTT gives a retained message the time of receipt, and a
  limit on age needs each tag's publish rate.
- **Name the field `retain`**: that is MQTT's word, and a cached value isn't retained.
- **A publish-on-change field on tag bindings**: a topology schema change, better made in its
  own issue when a plant needs it.
- **0.3 as a hard rule**: confidence is the model's estimate, so the status is the
  requirement and the number is a recommendation.

## Proof
- `scripts/verify.sh` ends with `VERIFY OK`.
- The PDF's envelope, Specialist and Status pages read correctly.
- The text gives one answer for each case tested in waterworks-ai#128: healthy, faulty, silent
  and partly silent.

## Changes during build
- Defined a live reading (good, or `uncertain` with `stale: false`), so two implementations
  can't disagree about which units are silent.
- Said how one verdict covers a silent unit and a live fault in the same area.
- Rendered and read the changed PDF pages (18, 21, 44, 49, 50, 54, 55): tables and bullets are clean.
