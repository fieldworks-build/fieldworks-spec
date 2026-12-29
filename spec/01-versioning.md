# Versioning

```text
Current version: 0.10
December 2026  ·  Sean Slavin  ·  fieldworks.build
```

## Version Numbering

FieldWorks uses semantic versioning. Version numbers follow the pattern MAJOR.MINOR.PATCH.

**Major version** — breaking changes to the conformant tool surface, schema changes that require adapter updates, or agent behavior changes that break existing deployments. A deployment built against v1.x must be reviewed before upgrading to v2.0.

**Minor version** — additive changes. New optional fields, new sections, new tools that do not break existing conformant adapters. A deployment built against v0.1 will continue to work on v0.2 without modification.

**Patch version** — corrections and clarifications. No behavioral changes. Patch releases do not require any deployment review.

> v0.x versions are pre-release. The framework architecture is established but the conformant tool surface and schema details are subject to change between minor versions. Implementations should expect the surface to stabilize at v1.0. When the spec reaches v1.0, the major/minor/patch stability guarantees apply in full.

## Version History

| Version | Date | Summary |
|:---|:---|:---|
| `0.1` | `2026-06` | Initial release. Introduction, Parts I–IV, Topology Builder, Audit Trail, Versioning sections. |
| `0.2` | `2026-07` | Added the Propose/Approve/Execute mechanism to Part III (SUPERVISED mode only). Documented as a new framework contract, not a description of existing behavior. |
| `0.3` | `2026-11` | Brought the spec up to date with what shipped since v0.2: tool annotations and result shapes in Part I, the four-mode trust ladder and reactive mode in Part III, the knowledge store and memory tool contract in Part IV, operator identity, and a new Part V for multi-plant deployments. |
| `0.4` | `2026-11` | Defined the FINDINGS and SUMMARY verdict blocks in Part III as the agent layer's output contract. |
| `0.5` | `2026-11` | Moved trust mode configuration into topology.yaml, defined the startup trust mode record, and defined the `decision`, `operator_id` and `auth_method` combinations that tell an operator's approval from the trust mode's. |
| `0.6` | `2026-12` | Tightened the verdict block parsing rules in Part III: streamed blocks close only on complete lines, a status may carry a qualifier but is otherwise one of the three, and nested bullets are not points. |
| `0.7` | `2026-12` | Defined follow-up turns in Part III: when an answer to an operator's further question carries a verdict block, and what the host does when it carries none. |
| `0.8` | `2026-12` | Added the optional `stale` field to readings in Part I, and defined in Part III what an agent does with an old one: it is never reported as current and never decides a status. |
| `0.9` | `2026-12` | Added an optional `Affected units` line to FINDINGS in Part III. Incidents go only to those units, and an incident record lists them apart from the units a session examined. |
| `0.10` | `2026-12` | Extended the verdict block parsing rules in Part III: a block may start under a markdown heading, and the rules say exactly where a blank line may come. |

New versions will be listed here as the spec evolves. Each entry links to the changelog below for detail on what changed.

## Changelog

**v0.10 — December 2026**

Part III — Verdict Blocks parsing, as decided in fieldworks-spec#44. The header line may be a markdown heading, such as `## FINDINGS:`. Until the bullet list starts, one blank line may come before a field that the block doesn't have yet, or before the list's label. Any other blank line ends the block, including one between the label and the first bullet, which v0.9 left unclear. The templates don't change.

Part III — implementation status notes updated for Verdict Blocks, the audit trail and the Propose/Approve/Execute primitive.

Every block that is valid in v0.9 stays valid, with the same status and confidence. Two results can change. An `Affected units` line after a blank line now belongs to the block. A block that v0.9 refused can now be the last complete one, which makes it the verdict.

A parser that refuses these forms conformed to v0.9 and doesn't conform to v0.10. Under the v0.x policy above, this ships as a minor release.

**v0.9 — December 2026**

Part III — FINDINGS has an optional line, `Affected units`, as decided in fieldworks-spec#38. It names every unit whose own condition is not Normal, and the parsing rules say how to read it. A block without the line is still valid. The three statuses don't change.

Part III — a host that sends a question to several Specialists tells each one which process area and units are its part.

Part III — Where verdicts go says which units a host shows a status on. Without usable affected units, it shows the status on the whole area.

Part III — in the incident record, `equipment` lists the units the session examined, and a new optional field, `affected_units`, lists the ones it found a problem on, as decided in fieldworks-spec#39. `status` uses the verdict's own spelling, not lowercase.

Part III — implementation status notes updated for Verdict Blocks and the audit trail.

Part IV — the host writes one Incident for each affected unit, and none when a finding names no usable units. It used to write them for all the equipment a Specialist covers, which gave healthy units a fault history.

Agents, verdict blocks and incident records that conform to v0.8 stay valid. Some hosts don't: one that writes Incidents for all covered equipment, sends several Specialists the bare question, lists only affected units in `equipment`, or writes a record's `status` in lowercase conformed to v0.8 and doesn't conform to v0.9. Under the v0.x policy above, this ships as a minor release.

Upgrade everything that parses verdicts before any prompt asks for the new line. A v0.8 parser ends the block there: it keeps the status and confidence and loses the key observations.

**v0.8 — December 2026**

Part I — new subsection in The VQT Response Envelope: Old values, as decided in fieldworks-spec#33. A reading may carry an optional `stale` field, which tells an old value from a live, doubtful one. Quality `uncertain` still covers both. A stale value is never good, an adapter that can't tell omits the field, and anything that stores readings must not record a stale value as a new sample. `browse` and `scan` entries that carry a value may carry `stale` too.

Part II — the missing attribute rules point to Part III for a reading that is old.

Part III — new subsection under Specialist: Old readings. It defines a live reading, and what a Specialist does with each kind. A unit with no live reading is `Anomaly Detected`, with a recommended confidence of 0.3 or lower. A unit with some live readings is judged on those. Cascade reports a fault found only in data that has stopped as history. The verdict block format and the three statuses don't change.

Part III — implementation status note added for Old readings.

The new field is optional, so an adapter that conforms to v0.7 still conforms. An agent that bases a status on an old value, or a pipeline that stores one as a new sample, conformed to v0.7 and doesn't conform to v0.8. Under the v0.x policy above, this ships as a minor release.

**v0.7 — December 2026**

Part III — new subsection in Verdict Blocks: Follow-up turns, as decided in fieldworks-spec#30. When an operator asks a further question in the same conversation, the agent answers that question instead of repeating its diagnosis. The answer carries a verdict block only if the agent's findings change the last reported status, or if the operator asks for a new diagnosis or overview. Otherwise the last reported status stands, and the host neither asks for a missing block nor infers a status from the prose. A Specialist that Cascade dispatches for a diagnosis still always ends with FINDINGS.

Part III — implementation status note updated: fieldworks-core 1.9.0 provides the follow-up instruction, and waterworks-ai 3.8.0 uses it.

v0.6 made FINDINGS mandatory on every Specialist response, so a host that follows it treats a follow-up without a block as a missing verdict and asks again. Under v0.7 that host is not conformant. Under the v0.x policy above, this ships as a minor release.

**v0.6 — December 2026**

Part III — Verdict Blocks parsing, as decided in fieldworks-spec#25. While a response streams, a block counts only once a complete line after it closes it: the line still being written never closes a block, and a blank line before the bullet list waits for the line after it. Text after a recognized status, such as `Normal (recovered from an earlier fault episode)`, is a qualifier and not part of the status, and a block whose status is any other value is not a verdict. A line indented under a bullet belongs to that bullet: a nested bullet is part of the block but not a point. The parsed verdict carries the qualifier.

Part III — FINDINGS and SUMMARY now say `Status` is exactly one of the three values and the key observations or key points are three to five one-line bullets with no sub-bullets, with the analysis outside the block. A missing verdict now means no valid FINDINGS block, so the host's one follow-up call also covers a block with a free-text status.

Part III — implementation status note updated: fieldworks-core 1.8.0 implements these rules.

A qualified status that v0.5 called unknown now parses as one of the three, and a parser that follows v0.5's streaming rule reports some blocks earlier than v0.6 allows. Both change what a conformant parser returns. Under the v0.x policy above, this ships as a minor release.

**v0.5 — November 2026**

Part II — `facility` gains `trust_mode` (optional, default supervised), `trust_mode_notes` and `autonomous_notify_channel`. The topology validator rejects an autonomous facility with no notification channel.

Part III — Trust mode configuration now lives in topology.yaml, as decided in fieldworks-spec#17; v0.3 and v0.4 still placed it in the aggregator configuration. The host writes a `trust_mode_configured` record to the compliance log at startup, and consecutive startup records with different modes show a mode edited between restarts.

Part III — Dispatch now defines how a record shows who decided. `decision`, `operator_id` and `auth_method` together tell an operator's approval from the trust mode's: `auto_approved` and `recommended` appear only with `auth_method: trust_mode` and an `operator_id` of `trust-mode:<mode>`. No separate disposition field is needed.

Part III — implementation status note updated: fieldworks-core 1.6.0 implements both, and waterworks-ai 3.5.0 records honest approvers and the startup record.

Moving trust mode out of the aggregator configuration would break a deployment that set it there, but no implementation ever read it from that location. Under the v0.x policy above, this ships as a minor release.

**v0.4 — November 2026**

Part III — new section: Verdict Blocks. Every Specialist and the Historian end with a FINDINGS block, and Cascade opens an overview with a SUMMARY block. The section defines the three statuses and their severity order, both templates and their required fields, the parsing rules a conformant parser applies, and the missing-verdict rule: a Specialist without a verdict is unknown, never Normal. The incident record's `status` and `confidence` now come from the verdict.

Part III and Part V — implementation status notes updated: fieldworks-core 1.4.0 provides the enterprise layer's plant-agnostic logic, and 1.5.0 provides the verdict templates and parser.

This is an additive, non-breaking change. The blocks were already in use; this release writes them down.

**v0.3 — November 2026**

The first release built from the Markdown source. Since v0.2, fieldworks-core went from 1.0.x to 1.3.0 and the spec fell behind it. This release brings the text up to date and specifies the contracts the next round of framework work will implement.

Source — the spec moved from a Pages document to Markdown in the fieldworks-spec repository, and CI builds the PDF. No content change.

Part I — new: Tool annotations. Read tools declare `readOnlyHint: true`, `connect` and `disconnect` declare `destructiveHint: false`, and `write_tag` claims neither.

Part I — new: Result Shapes. `discover_tags`, `browse`/`scan` and `read_tag_history` wrap their lists in an object under `tags`, `entries` and `values`, as MCP requires.

Part I — Error Handling. `TIMEOUT` is conformant for an unknown tag when the protocol cannot determine non-existence, as with MQTT. `TAG_NOT_FOUND` remains required whenever it can.

Part I — new: Operator identity. `operator_id` stays required and must name what the deployment actually authenticated: a user, a documented shared-credential value, or `trust-mode:<mode>`. Never a placeholder person.

Part II — the conformance suite list and `fieldworks test-adapter` invocation match the current CLI. `facility.site_id` is tied to Part V.

Part III — Trust Mode rewritten to the four modes fieldworks-core implements: advisory, supervised, collaborative and autonomous, with the dispatch table, what the host supplies and the `trust_mode_changed` record. The three-rung ladder and its "assisted" mode are removed. The Propose/Approve/Execute scope boundary no longer calls dispatch unimplemented.

Part III — audit record schema gains `auth_method` next to `operator_id`.

Part III — new: Reactive Mode. Detect, Deadband filter, route by severity, with the framework/host split.

Part IV — the knowledge store (`KnowledgeClient`) joins as a fifth store. The memory server is specified as framework clients plus a tool contract, using the tool names the reference server exposes. The lifecycle describes what runs: agents read memory, the host writes it. Cascade shared memory and OperatorDecision writes move to planned.

Part V — new: The Enterprise Layer. Plant boundaries, the `enterprise.yaml` schema and validation, `site_id` end to end, federated read and the cross-plant orchestrator. The orchestrator cannot propose writes at any plant.

> Several v0.3 changes tighten what counts as conformant: required annotations, wrapped list results, the removal of "assisted", and the renamed memory tools. Under the v0.x policy above, these ship in a minor release. Every published adapter already meets the Part I changes.

**v0.2 — July 2026**

Added the Propose/Approve/Execute mechanism to Part III, extracted from the waterworks-ai reference application into a shared, framework-level contract.

Part III — new section: The Propose/Approve/Execute Primitive. Defines the propose/hold/approve-or-deny flow, the division of responsibility between framework and host, the two-tier audit record (compliance vs. operational) and the current scope boundary (SUPERVISED mode only; ADVISORY, COLLABORATIVE, and AUTONOMOUS mode-dispatch logic remain unimplemented).

This is an additive, non-breaking change per the versioning policy defined below.

**v0.1 — June 2026**

Initial publication of the FieldWorks Framework Specification.

Introduction — framework overview, three-layer architecture, design philosophy, audience guide.

Part I — Protocol layer specification. Nine required tools, VQT response envelope, error handling, naming conventions, conformance requirements, reference implementations.

Part II — Plant layer specification. topology.yaml schema, aggregator.json schema, equipment type and instance modeling, fault modes, topology builder, legacy mode, validation, modeling imperfect plants.

Part III — Agent layer specification. Five fixed agents (Cascade, Specialist, Historian, Deadband, Millwright), diagnostic and action paths, trust mode ladder, audit trail contract.

Part IV — Memory layer specification. Four-store architecture (LadybugDB, DuckDB, InfluxDB, specialist memory files), memory-mcp server, memory lifecycle, Phase 2 planned extensions.

Versioning — this section.

## Compatibility

### Spec version to implementation

The waterworks-ai reference implementation tracks the current spec version. The README documents which spec version it implements.

| Version | Date | Summary |
|:---|:---|:---|
| `0.1` | `2026-06` | waterworks-ai v0.1 — Phases 8–10 implemented. Protocol layer, plant layer, four-store memory, topology builder. |
| `0.2` | 2026-07 | fieldworks-core adds the Propose/Approve/Execute mechanism (SUPERVISED mode only). waterworks-ai has not yet migrated its existing action-path code onto it. |
| `0.3` | 2026-11 | fieldworks-adapters 1.0.5 and later conform to Part I. fieldworks-core 1.3.0 implements the conformance suite, trust dispatch and the memory clients. It does not yet record `auth_method` or the dispatch disposition, or provide Part V. waterworks-ai 3.3.0 implements reactive mode, the memory server and the enterprise layer. Its action path does not yet use fieldworks-core's trust layer or record `operator_id`. |
| `0.4` | 2026-11 | fieldworks-adapters 1.0.5 and later conform to Part I. fieldworks-core 1.5.0 adds the Part V enterprise layer (1.4.0) and the Verdict Blocks templates and parser. It does not yet record `auth_method` or the dispatch disposition, or load `facility.trust_mode`. waterworks-ai 3.4.0 runs its enterprise layer and verdict parsing on fieldworks-core, meeting Part V's validation, federated-read and audit rules. Its action path does not yet use fieldworks-core's trust layer or record `operator_id`. |
| `0.5` | 2026-11 | fieldworks-adapters 1.0.5 and later conform to Part I. fieldworks-core 1.6.0 reads `facility.trust_mode`, writes the `trust_mode_configured` record, and records `auth_method` on action events, refusing a record whose `decision`, `operator_id` and `auth_method` disagree. waterworks-ai 3.5.0 records an honest `operator_id` and `auth_method` on every operator decision, checked by fieldworks-core, and writes the startup record. Its approval flow and action table are still its own, and it always runs SUPERVISED. It logs any other configured mode but does not honor it. |
| `0.6` | 2026-12 | fieldworks-adapters 1.0.5 and later conform to Part I. fieldworks-core 1.8.0 implements the v0.6 verdict parsing rules, and 1.7.0 added the adapter conformance checks Part II lists. waterworks-ai 3.7.0 requires fieldworks-core 1.8.0 in chat-ui and its enterprise services, so its verdict parsing follows v0.6, and its single-agent prompt carries the FINDINGS and SUMMARY instructions. Its approval flow and action table are still its own, and it always runs SUPERVISED. |
| `0.7` | 2026-12 | fieldworks-adapters 1.0.5 and later conform to Part I. As of 1.0.8, mqtt-mcp reports a value the broker retained as uncertain instead of good, as Part I's definition of quality requires. fieldworks-core 1.9.0 provides the follow-up instruction. waterworks-ai 3.8.0 requires fieldworks-core 1.9.0 in chat-ui and its enterprise services, and follows the follow-up rules in single-agent, multi-agent and enterprise conversations. Its approval flow and action table are still its own, and it always runs SUPERVISED. |
| `0.8` | 2026-12 | fieldworks-adapters 1.0.5 and later conform to Part I, with one exception: before 1.1.1, opcua-mcp's `get_node_tree` returns values without quality or timestamp. As of 1.1.0, mqtt-mcp and opcua-mcp report `stale`. fieldworks-core 1.10.0 puts the old-reading rules in its Specialist and orchestrator prompts, provides the notes that name signals with no live reading, and checks `stale` in the adapter conformance suite. waterworks-ai 3.9.0 requires fieldworks-core 1.10.0 in chat-ui and the 1.1.0 adapters, and follows the old-reading rules in single-agent, multi-agent and enterprise diagnoses. Its reactive monitor still raises alarms from values the broker retained. Its approval flow and action table are still its own, and it always runs SUPERVISED. |
| `0.9` | 2026-12 | fieldworks-adapters conform to Part I as for v0.8. fieldworks-core 1.13.0 puts the `Affected units` line in its FINDINGS template, parses it, and provides the note that tells a Specialist its part of a question. Its prompt doesn't say that a unit with no live reading is affected, and it excludes units that only feel a fault's effects, even if their own readings are abnormal. waterworks-ai 3.10.0 requires fieldworks-core 1.13.0 in chat-ui, sends that note, and writes Incidents only for the affected units. Its incident records don't yet carry `affected_units`, their `equipment` misses units read by a call that names none, and they hold unit names instead of IDs. Its reactive monitor still raises alarms from values the broker retained. Its approval flow and action table are still its own, and it always runs SUPERVISED. |
| `0.10` | 2026-12 | fieldworks-adapters conform to Part I as for v0.8. fieldworks-core 1.13.1 implements the v0.10 parsing rules. Its notes to a Specialist now say that a unit with no live reading is affected, and that an abnormal reading counts even if the cause is elsewhere. Its FINDINGS prompt still excludes units that only feel a fault's effects. waterworks-ai 3.11.1 requires fieldworks-core 1.13.1 in chat-ui, which parses every verdict, including the enterprise layer's. As of 3.11.0, its incident records carry `affected_units` and hold unit IDs, its reactive monitor judges only live readings, and it dispatches actions by the configured trust mode. It honors SUPERVISED and ADVISORY, and runs COLLABORATIVE and AUTONOMOUS as SUPERVISED, with a notice to the operator. It writes no incident record for a reactive warning or a local-model session, and records a multi-agent follow-up's `mode` as `multi-followup`. Its approval flow and action table are still its own. |

### Breaking change policy

Breaking changes increment the major version. The following are considered breaking:

- Removing or renaming a required tool from the conformant tool surface.
- Changing the VQT response envelope schema in a way that breaks existing consumers.
- Changing required fields in topology.yaml or aggregator.json.
- Changing the LadybugDB schema in a way that requires migration of existing graphs.
- Changing agent behavior in a way that breaks existing operator workflows.

The following are not breaking and increment the minor version:

- Adding new optional fields to any schema.
- Adding new tools to the conformant surface that do not replace existing ones.
- Adding new sections or parts to the specification.
- Adding new event types to the audit trail.
- Adding new trust mode configurations.

### Deprecation policy

Features deprecated in a minor version are supported for at least one full major version before removal. Deprecated features are marked in the specification with a deprecation notice and the target removal version.

No features are deprecated as of v0.3.

## Contributing to the spec

The FieldWorks Framework Specification is maintained in the FieldWorks GitHub organization. Its source is Markdown, in the `spec/` directory of the fieldworks-spec repository. The PDF for each release is built from that source. Proposed changes go through a review process before being incorporated.

**Bug reports and clarifications** — open an issue in the fieldworks-spec repository. Patch releases are cut regularly to incorporate clarifications.

**Additive proposals** — open a pull request with the proposed text. Additive changes that do not break existing implementations are incorporated into the next minor release.

**Breaking change proposals** — open an issue for discussion before writing spec text. Breaking changes require a clear migration path and are batched into major releases.

**Changes that come with code** — when a change to fieldworks-core or fieldworks-adapters alters a contract this specification defines, open the spec pull request first or alongside the code, and link the two. The code then implements written text rather than the text catching up with the code.

> The reference implementations are authoritative when the spec is ambiguous. If a reference implementation and the spec disagree, the spec takes precedence and the implementation is a bug — unless the spec is genuinely unclear, in which case a clarification patch is issued first.
