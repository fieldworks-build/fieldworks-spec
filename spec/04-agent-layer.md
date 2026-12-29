# Part III - The Agent Layer

## Overview

The agent layer is where reasoning happens. It sits above the plant layer, receives queries from operators, reads from the protocol surface through the aggregator, and returns findings or executes actions. It never touches the protocol layer directly. It never bypasses the aggregator. It never acts without leaving a record.

The agent layer has five fixed agents. Their names are drawn from industrial vocabulary. That is not an accident. The names carry meaning that people who work in plants will recognize immediately.

- **Cascade** — orchestrates. The entry point for every query. Loads plant context, routes to Specialists, synthesizes findings.

- **Specialist** — diagnoses. One per process area, defined by topology. Knows its area in depth.

- **Historian** — provides time dimension. Consulted when trend context adds value to a diagnosis.

- **Deadband** — validates. Noise or signal? The gate between the diagnostic path and the action path.

- **Millwright** — executes. Write access only. Called when things need to change.

The agent layer has two paths. The diagnostic path runs on every query. The action path runs only when a validated finding warrants intervention. The audit trail runs on both, always, without exception.

## The Two Paths

### The diagnostic path

The diagnostic path is the path of understanding. It begins when Cascade receives a query and ends when Cascade returns a synthesized finding to the operator. Every query travels the diagnostic path. Most queries go no further.

- Cascade receives the query and loads plant context from topology.yaml.

- Cascade determines which process areas are relevant and dispatches the corresponding Specialists.

- Each Specialist reads current tag values through the aggregator and evaluates them against the equipment type definitions and fault mode descriptions in its process area.

- When trend context adds diagnostic value, Cascade dispatches the Historian to read historical data for the relevant tags.

- Cascade synthesizes the Specialist and Historian findings into a coherent response and returns it to the operator.

The diagnostic path is read-only. No tags are written. No state changes. The operator receives a finding and decides what to do with it.

### The action path

The action path is the path of intervention. It begins when a diagnostic finding warrants a control action and ends when the outcome of that action is confirmed and logged. Not every finding leads to the action path. Many findings are advisory. The action path is taken only when something needs to change.

- A diagnostic finding identifies a condition that warrants intervention.

- Deadband validates the finding. Is this noise or signal? Does the condition meet the threshold for action given its duration, trend direction, and confidence?

- If Deadband validates the finding as signal and the action is destructive, the trust mode decides what happens to it. Destructive actions include setpoint writes, alarm acknowledgements, mode changes, and any operation that cannot be trivially undone.

- The operator approves or denies. In supervised mode this step is always present. In collaborative mode it is present when the proposed value falls outside the target's normal range. In autonomous mode it is bypassed within topology-defined limits, but the operator is notified. In advisory mode the action is only ever a recommendation, and the operator carries it out.

- Millwright receives the approved action, executes it through the aggregator, confirms the outcome, and logs every step.

The action path always produces an audit record regardless of trust mode. An autonomous action that bypassed operator approval is logged as clearly as one that required it. The log is the accountability mechanism. It cannot be disabled.

## Reactive Mode

In query-response operation, nothing happens until an operator asks. Reactive mode adds a second trigger: the plant itself. The deployment watches incoming process data, and when a value leaves its normal range, the agent layer wakes without being asked. The operator hears about a developing condition before they think to ask.

Reactive mode is opt-in per deployment. It does not replace query-response. Both run side by side.

### The reactive sequence

- **Detect.** A monitor watches live process values against each attribute's `normal_range` from topology.yaml. An excursion becomes an anomaly carrying the equipment instance, the attribute, the value, the normal range and a severity. The severity comes from the graph's FaultMode nodes for that equipment type and attribute.

- **Filter.** Deadband receives the anomaly and answers one question: escalate or suppress. It checks whether the excursion is sustained, which way it is trending and whether confidence clears the threshold for its severity. A suppressed anomaly is logged and goes no further.

- **Route by severity.** An escalated anomaly is handled according to its severity tier:

  - **Advisory:** surfaced to the operator. No agents run.

  - **Warning:** surfaced at once, then diagnosed by the specialists for the affected process area. Their findings follow the alert.

  - **Critical:** surfaced at once, then diagnosed by the full Cascade path, which may propose an action. Any proposal goes through trust-mode dispatch exactly as one from a query would.

- **Log.** Every step is recorded in the audit trail: the anomaly, Deadband's verdict and reason, what was surfaced and the diagnosis.

The alert never waits for its diagnosis. A critical diagnosis can block on an action proposal for as long as the operator takes to answer it. An alert held until then would hide the most urgent conditions for minutes, from every operator who is not looking at the approval.

### What the framework provides, what the host provides

**Framework provides:** the Deadband contract in `fieldworks.agents.deadband`. That is its three tool schemas, its system prompt, the ISA-18.2 severity tiers (advisory, warning, critical) and the convention for parsing an ESCALATE or SUPPRESS verdict. `check_confidence_threshold` needs no data source and is implemented in full.

**Host provides:** the monitor and its transport, the data behind `verify_sustained` and `get_trend_direction` (they need near-real-time process history, which a plant-agnostic framework cannot assume), routing by severity, delivery to the operator, and rate limiting such as per-equipment cooldowns.

The waterworks-ai reference application implements reactive mode with an MQTT monitor, Deadband on a fast model and Cascade waking for warnings and criticals.

## The Agents

### Cascade

Orchestrator. The entry point for every query.

Cascade is always in control, never in a hurry. It does not diagnose. It does not execute. It orchestrates — loading context, dispatching the agents that have the knowledge for the task, and synthesizing what they return into something an operator can use.

Cascade is the only agent the operator interacts with directly. Everything else happens behind it. When an operator asks a question, they are talking to Cascade. When they receive a finding, it came from Cascade. What Cascade synthesized to produce that finding is the agent layer at work.

What Cascade knows

- The full topology — every process area, every equipment type, every instance, every fault mode.

- Which Specialists exist and which process areas they are responsible for.

- The current trust mode and what it permits.

- The audit trail contract and its logging obligations.

Cascade does not know raw tag values. It does not read from the protocol surface directly. It knows the plant as a model and dispatches agents that know the plant as data.

What Cascade does

- Receives operator queries and determines scope — which process areas are relevant, which agents to dispatch.

- Loads plant context from topology.yaml and injects it into Specialist system prompts.

- Dispatches Specialists in parallel when a query spans multiple process areas.

- Tells each Specialist its part of the question. When a question goes to several Specialists, the host passes on the operator's question unchanged and adds which process area and units are this Specialist's part, and that its status is about those units only, whatever the question is about. The Historian covers no process area, so it gets the question alone.

- Dispatches the Historian when trend context would improve diagnostic quality.

- Synthesizes findings from multiple Specialists into a coherent, operator-facing response, opening an overview with a SUMMARY block (see Verdict Blocks).

- Routes validated findings to the action path when Deadband determines intervention is warranted.

- Logs query receipt, dispatch decisions, and response synthesis to the audit trail.

What Cascade does not do

- Read tag values directly from the protocol surface.

- Execute write operations.

- Bypass Deadband on the action path.

- Make diagnostic judgments that belong to a Specialist.

- Report old data as the present. A fault found only in data that has stopped, including one the Historian found, is history and not the current status. A live fault elsewhere still sets the overall status.

- Return findings without logging them.

### Specialist

Diagnostician. One per process area, defined by topology.

Specialists are the diagnostic intelligence of the framework. Each one is responsible for a single process area. Each one is instantiated from the topology at startup, not hardcoded. Change the topology, change the Specialists. Add a process area, get a new Specialist.

A Specialist knows its process area the way a good field engineer knows their section of the plant. It knows the equipment, the normal operating ranges, the fault mode patterns, the tag bindings, and the confidence level of each binding. It reads current values and evaluates them against that knowledge.

What a Specialist knows

- The equipment instances in its process area — types, attributes, tag bindings, confidence, notes.

- The normal operating ranges for every instrumented attribute on every instance.

- The fault mode descriptions for every equipment type in its area.

- Which tag bindings are verified, inferred, or suspect.

- Which attributes are missing from which instances, and why.

This knowledge is injected into the Specialist system prompt at instantiation time by Cascade, built from topology.yaml. The Specialist does not query the topology at runtime. It receives its context fully formed.

What a Specialist does

- Reads current tag values through the aggregator for all bound tags in its process area.

- Evaluates current values against normal operating ranges.

- Reasons against fault mode descriptions to identify conditions that match known failure patterns.

- Qualifies findings based on binding confidence — verified findings are stated clearly, inferred findings are flagged, suspect bindings are noted.

- Notes missing attributes explicitly rather than silently excluding them from the diagnosis.

- Returns its finding to Cascade with condition assessment, supporting evidence and recommended action if warranted, closing with a FINDINGS block (see Verdict Blocks).

What a Specialist does not do

- Read tags outside its assigned process area.

- Call write operations.

- Access historical data directly. It requests historical context through Cascade, which dispatches the Historian.

- Make action decisions. It returns findings. Deadband and the action path handle what happens next.

Specialists are dynamic. The topology defines how many exist and what they know. The framework instantiates them at startup by calling `build_specialist_prompt()` for each process area defined in topology.yaml.

```python
def build_specialist_prompt(process_area, equipment_instances, equipment_types):
    # Load all instances belonging to this process area
    # For each instance, load type definition, attribute schema,
    # fault modes, tag bindings with confidence and notes
    # Build a system prompt that gives the Specialist complete
    # knowledge of its area without requiring runtime topology queries
    ...
```

The output is a system prompt that is the Specialist's complete operating context. A water treatment plant with three process areas produces three Specialists. A refinery with twelve process areas produces twelve. The framework code does not change.

#### Old readings

A reading is evidence about the present only if it is live. The optional `stale` field in the VQT envelope (Part I) says whether it is, and a Specialist treats each case differently:

| Reading | What the Specialist does |
|:---|:---|
| `stale: true` | Reports it as the last known value, never as the current one. It never decides a status. |
| Quality uncertain, `stale: false` | Uses it, and says the quality is uncertain. It may show a fault in progress. |
| Quality uncertain, no `stale` | Says the value may be old. It doesn't decide a status alone. |

A reading with quality bad is not used for decisions, whatever its `stale` field says.

A reading counts as live when its quality is good, or when it is uncertain with `stale: false`. From that:

- **A unit with no live reading** is `Anomaly Detected`, never `Normal` or `Fault Detected`, because nothing is known about its present condition. Its first key observation says there is no live reading. Its confidence should be 0.3 or lower. The last known values may follow as history.

- **A unit with some live readings** is judged on those. The Specialist names the signals that are missing.

- **A verdict that covers several units** takes the most severe status, as always. When a live fault sets it, the confidence is that fault's, and the key observations still name any unit with no live reading.

> A device that publishes only when its value changes can be healthy and still look silent. The framework has no way to mark such a device yet, so a unit whose only signals behave this way reads as `Anomaly Detected`.

> **IMPLEMENTATION STATUS**
>
> *fieldworks-core puts these rules in its Specialist and orchestrator prompts as of 1.10.0. Smaller models don't follow them reliably from the prompt alone, so its `LiveSignals` also writes a short note, naming the signals with no live reading, for the host to place beside a Specialist's tool results and in Cascade's input. mqtt-mcp and opcua-mcp report `stale` as of 1.1.0. The waterworks-ai reference application uses the prompts and the notes as of 3.9.0.*

### Historian

Time dimension specialist. Consulted on demand.

Most diagnostic questions are answered by current values. A pump running outside its normal pressure range is a finding right now. The Historian is not needed for that.

Some diagnostic questions require time. Is the vibration increasing or has it been elevated for weeks? Did the pressure drop suddenly or has it been drifting? Is this the first time this fault has appeared or a recurring pattern? The Historian answers those questions.

Cascade decides when to dispatch the Historian. Not every query warrants historical context. Dispatching it unnecessarily adds latency and cost. Cascade makes the call based on whether the query or the Specialist findings suggest that trend data would change the diagnosis.

```jsonc
// Session opens — Cascade receives the query
{"ts":"2026-06-02T16:03:49.728265+00:00","event":"session_start",
 "session_id":"fd01fb5e...","model":"multi/claude-sonnet-4-6",
 "user_message":"give me a health overview of the plant"}

// Three specialists fan out simultaneously — note near-identical timestamps
{"ts":"2026-06-02T16:03:51.678591+00:00","event":"tool_call",
 "tool":"mqtt__get_full_topic_tree","args":{},"specialist":"treatment"}
{"ts":"2026-06-02T16:03:51.708151+00:00","event":"tool_call",
 "tool":"mqtt__get_full_topic_tree","args":{},"specialist":"distribution"}
{"ts":"2026-06-02T16:03:51.727619+00:00","event":"tool_call",
 "tool":"mqtt__get_full_topic_tree","args":{},"specialist":"intake"}

// Results return as each specialist completes
{"ts":"2026-06-02T16:03:51.805003+00:00","event":"tool_result",
 "tool":"mqtt__get_full_topic_tree","result":"Plant\n  WTP...",
 "specialist":"distribution"}

// Historian dispatched for time dimension
{"ts":"2026-06-02T16:03:52.140873+00:00","event":"tool_call",
 "tool":"influxdb__query",
 "args":{"flux_query":"from(bucket: \"waterworks\")..."},
 "specialist":"historian"}

// Cascade synthesizes and returns — session closes
{"ts":"2026-06-02T16:04:30.735441+00:00","event":"response",
 "text":"# Plant Health Overview — Synthesized Diagnostic Report..."}
```

What the Historian knows

- The historian configuration from topology.yaml — default lookback window, maximum lookback, resolution, data source.

- Which tags are bound to which equipment instances and attributes.

- Normal operating ranges for the attributes it is asked to analyze.

What the Historian does

- Reads historical tag data through the aggregator using read_tag_history.

- Analyzes trend direction, rate of change, and duration of exceedance.

- Identifies recurring patterns — has this fault mode appeared before, how often, under what conditions.

- Provides time-stamped context that sharpens or qualifies Specialist findings.

- Returns a structured time dimension finding to Cascade for synthesis.

What the Historian does not do

- Diagnose independently. It provides time context to findings that originate from Specialists.

- Read current values. That is the Specialist's job.

- Initiate action path requests. It returns findings to Cascade.

> The Historian is a peer to the Specialists, not a subordinate. Cascade dispatches it with the same authority as a Specialist. The distinction is scope. Specialists own a process area in the present, the Historian owns the time dimension across all areas.

### Deadband

Validator. The gate between diagnosis and action.

Deadband is named for one of the most fundamental concepts in process control. A deadband is a range around a setpoint within which no corrective action is taken. Small deviations are ignored. Only deviations that exceed the band trigger a response. This prevents the control system from chasing noise.

The Deadband agent does exactly this for the action path. It receives a diagnostic finding and asks, is this noise or signal? A single reading outside normal range is not necessarily a problem. A sustained exceedance with a deteriorating trend and high-confidence instrumentation is. Deadband knows the difference.

Deadband plays the same role at the front of reactive mode. Before any agent wakes, it decides whether an anomaly the monitor detected is worth escalating (see Reactive Mode). Its three tools are `verify_sustained`, `get_trend_direction` and `check_confidence_threshold`.

What Deadband evaluates

- **Duration** — how long has the condition been present? A transient spike is different from a sustained deviation.

- **Trend direction** — is the condition stable, improving, or deteriorating? A deteriorating trend with sustained exceedance is more urgent than a stable one at the same level.

- **Confidence** — how reliable is the instrumentation supporting the finding? A finding based on verified bindings and good quality signals carries more weight than one built on inferred bindings or uncertain quality.

- **Fault mode match** — does the pattern match a known fault mode description, or is it anomalous without a recognized pattern? Known fault modes with established diagnostic heuristics are more actionable.

- **Severity** — what severity did the equipment type assign to this fault mode? Advisory, warning, and critical have different thresholds.

Deadband outcomes

- **Noise** — condition does not meet the threshold for action. Finding is returned to Cascade as advisory. Logged. No action path.

- **Signal** — condition meets the threshold. A non-destructive action proceeds. A destructive action goes to trust-mode dispatch, which decides whether it waits for operator approval (see Trust Mode).

> Deadband does not decide what action to take. It decides whether the finding warrants action at all. The action itself is proposed by the Specialist finding and executed by Millwright. Deadband is the gate, not the planner.
Deadband has a destructive action threshold. Any operation that changes control system state in a way that cannot be trivially undone is destructive. The threshold is intentionally broad. When in doubt, require approval.

- Setpoint writes — any write to a control setpoint.

- Mode changes — automatic to manual, run to standby, and similar state transitions.

- Alarm acknowledgements — clearing an active alarm from the system.

- Permissive overrides — any action that bypasses an interlock or safety permissive.

- Inhibits — suppressing an alarm or protection function.

Non-destructive operations such as reading values, generating reports or sending notifications, do not require approval regardless of trust mode.

### Millwright

Executor. Write access only. Called when things need to change.

A millwright is the tradesperson who installs, maintains, and repairs industrial machinery. They are the person who actually turns the wrench. In the agent layer, Millwright is the only agent that touches the control system. Everything else observes and reasons. Millwright acts.

Millwright is not called often. Most queries are diagnostic. Millwright is called when a validated finding has been approved for action and something in the plant needs to change. When it is called, it acts deliberately, confirms the outcome, and documents everything.

What Millwright knows

- The approved action — what tag, what value, what units, which operator approved it, what reason was given.

- The topology write permissions for the target tag — what the hard limits are, what ramping is configured.

- The current value of the target tag before the write.

- The audit trail contract — what it must log and when.

What Millwright does

- Reads the current value of the target tag before acting.

- Validates the proposed write value against topology hard limits. If the value exceeds the limit, the action is rejected regardless of who approved it.

- Executes the write through the aggregator using write_tag with operator_id and reason.

- Ramps to the target value when a ramping profile is configured, rather than stepping directly.

- Reads the tag value after the write to confirm the change took effect.

- Logs pre-write value, write action, post-write value, operator_id, reason, and outcome to the audit trail.

- Returns a structured execution report to Cascade.

What Millwright does not do

- Initiate actions. It receives approved actions from the action path. It does not decide on its own that something should change.

- Override topology hard limits. Not for any reason. Not at any trust mode. The limits are absolute.

- Execute without logging. Every Millwright action produces an audit record.

- Assume success. It always confirms the outcome by reading back the written value.

> Millwright's constraint is not a limitation of the framework. It is a design principle. The agent that executes is the most constrained agent in the system. Cascade has broad context. Specialists have deep knowledge. Deadband has judgment. Millwright has one job. Execute what it has been given, within the limits it has been set, and document what happened.

## Verdict Blocks

An agent answers in prose for the operator. The rest of the system needs that answer as data: the status shown on a piece of equipment or a process area, the session summary, the incident record, and the cross-plant summary in Part V. Two fixed blocks carry it. A **FINDINGS** block closes every Specialist response, and a **SUMMARY** block opens Cascade's answer to an overview question. Together they are the agent layer's output contract.

### Status

Both blocks carry one of three statuses, ordered from least to most severe:

| Status | Meaning |
|:---|:---|
| `Normal` | Nothing outside expected operation. |
| `Anomaly Detected` | Something is outside expected operation, without a confirmed fault, or a unit has no live reading (see Old readings). |
| `Fault Detected` | A fault is confirmed or strongly indicated. |

When a verdict covers several things, its status is the most severe among them: one unit at `Fault Detected` makes a process area `Fault Detected`. Anything without a valid verdict, such as an agent that returned none or a status outside these three, is *unknown*. Unknown is never Normal: it ranks at least `Anomaly Detected` when statuses are combined.

A unit with no live reading is not unknown. Its Specialist returned a valid verdict, and that verdict is `Anomaly Detected`.

### FINDINGS

Every Specialist, and the Historian, ends its response with the block below. The one exception is a conversational follow-up (see Follow-up turns).

```text
FINDINGS:
Status: Normal | Anomaly Detected | Fault Detected
Confidence: 0.0–1.0
Affected units: none | names, separated by commas
Key observations:
- [bullet points]
```

`Status` and `Confidence` are required. `Confidence` is a number from 0.0 to 1.0 that reflects instrumentation quality and how strongly the evidence matches a known pattern, so a finding built on suspect bindings carries a lower one. `Key observations` is optional. `Status` is exactly one of the three values. Key observations are a few one-line bullets, three to five, with no sub-bullets.

`Affected units` is optional. It names every unit the Specialist covers whose own condition is not Normal, including a unit with no live reading (see Old readings), by its name or ID in topology.yaml. A healthy unit is not listed, even if the analysis mentions it. A unit whose own readings are abnormal is listed, even if the cause is elsewhere. When `Status` is Normal, the value is `none`.

The block has one status for all the units it lists: the most severe among them. When their conditions differ, the key observations say which unit has which.

The block comes last, after the reasoning and evidence it summarizes. It is a summary of the analysis, not a place for it.

### SUMMARY

When the operator asks for an overview of an area, a plant or (Part V) an enterprise, Cascade opens its answer with:

```text
SUMMARY:
Status: Normal | Anomaly Detected | Fault Detected
Overview: [one or two plain-language sentences]
Key points:
- [bullet points — omit the list entirely if there is nothing notable]
```

`Status` and `Overview` are required. `Key points` is optional. `Status` is exactly one of the three values. Key points are a few one-line bullets, three to five, with no sub-bullets. The block comes first, before any per-area detail, so the conclusion is never pushed past a response length limit. That detail goes after the block, never inside it. A conversational follow-up that isn't a fresh overview carries no SUMMARY (see Follow-up turns).

### Follow-up turns

A follow-up turn is an operator's further question in a conversation where the same agent already gave its answer, such as "is flow still dropping?" after a diagnosis. The agent answers that question. It doesn't repeat the diagnosis.

A follow-up turn carries a verdict block in two cases:

- What the agent found changes the status last reported in the conversation.

- The operator asks for a new diagnosis or overview.

Otherwise it carries no block, and the last reported status stands. A host changes a displayed status only from a turn that carries a verdict. It never infers one from the prose.

A Specialist that Cascade dispatches for a diagnosis is not on a follow-up turn, even when the operator's question is one. It always ends with FINDINGS.

### Parsing

A conformant parser reads both blocks by these rules, which accept what models actually write:

- A block starts at a line holding only `FINDINGS:` or `SUMMARY:`. That line may be a markdown heading: one to six `#`, then a space, as in `## FINDINGS:`. Labels are case-insensitive and may be wrapped in markdown bold (`**Status:**`).

- Field lines follow the header, then the bullet list, which starts at its label, `Key observations:` or `Key points:`. A line indented deeper than the list's first bullet belongs to the bullet above it: a nested bullet is part of the block but not a point, and wrapped text continues its bullet. An unindented line that is neither a field nor a bullet ends the block.

- Until the list starts, one blank line may come before a field line or before the list's label. The field must belong to that kind of block, and the block must not have it yet. Any other blank line ends the block, including a second one in a row and one after the list's label.

- A block missing a required field is not a verdict.

- If a response holds more than one complete block, the last one is the verdict.

- While a response is still streaming, a block counts only once a complete line after it closes it, so a half-written list is never reported. The line still being written never closes a block, and a blank line before the list's label waits for the line after it, which may continue the block. At the end of the response, the end of the text closes it too.

- A status matches its canonical spelling case-insensitively, ignoring markdown bold and a trailing period. Text after a recognized status, such as `Normal (recovered from an earlier fault episode)`, is a qualifier: the status is `Normal`, and the qualifier is not part of it. A block whose status is any other value is not a verdict.

- Names in `Affected units` are separated by commas or semicolons. Markdown, square brackets, a trailing period and a remark in parentheses are not part of a name, and a repeated name counts once. `none` or an empty value is an empty list.

- A Normal verdict has no affected units, whatever the line says and also when it is missing. When any other verdict has no `Affected units` line, its affected units are *not given*, which is not the same as an empty list. The block is still valid.

The parsed verdict carries the block kind, status, any qualifier written after the status, confidence and affected units (FINDINGS), overview (SUMMARY), the top-level bullet points, and the exact block text, so a reader holding the response can show the prose without repeating the block.

The parser returns the affected units as the agent wrote them. The host matches each one to a unit the Specialist covers, by name or ID and ignoring case. It drops and logs a name that matches none. The names that remain are the verdict's *usable* affected units. The Historian covers no units, so its verdict never has any.

### A missing verdict

A Specialist that ends without a valid FINDINGS block (none, one missing a required field, or one whose status is not one of the three) has not finished. The host must try once to obtain one, and the reference implementation makes a single follow-up call that is constrained to begin the block. If that also fails, the Specialist's status is unknown and is reported that way. It is never left out of a combined status and never shown as Normal.

A follow-up turn without a block is not a missing verdict, and the host doesn't ask for one.

### Where verdicts go

- **Equipment and area status.** A Specialist's FINDINGS status is the status of the process area it covers. The host shows that status on its usable affected units and shows the area's other units as Normal. For an affected unit the status is an upper limit, not a diagnosis: a unit with no live reading, listed beside a faulted one, is still only `Anomaly Detected`, as the key observations say. When a verdict that is not Normal has no usable affected units, the host doesn't know which units are Normal. It shows the status on the whole area and never shows a unit there as Normal on the strength of that verdict.

- **Incident record.** A Specialist verdict that is not Normal produces an incident record (see The incident record). Its `status` is the verdict's status, and its `confidence` is the FINDINGS confidence. Its usable affected units go into the record's `affected_units`.

- **Memory.** The same verdict triggers the Incident nodes the host writes to the knowledge graph, one for each usable affected unit (Part IV, The Memory Lifecycle).

- **Cross-plant answers.** A plant's SUMMARY verdict is what the cross-plant orchestrator receives from `diagnose_plant` (Part V).

> **IMPLEMENTATION STATUS**
>
> *fieldworks-core provides both templates and the parser as `fieldworks.agents.verdict` as of 1.5.0, and its specialist and orchestrator prompt builders embed the blocks. 1.8.0 implements the v0.6 parsing rules: streaming close, status qualifiers (as `status_note`) and nested bullets. 1.9.0 adds `FOLLOW_UP_INSTRUCTION`, which a host sends on a follow-up turn, and waterworks-ai 3.8.0 sends it. 1.13.0 adds the `Affected units` line, which `parse()` returns as `units`, and `specialist_question()`, which adds a Specialist's part to the operator's question. Smaller models follow that note next to the question, but not reliably from the system prompt. waterworks-ai 3.10.0 uses both. 1.13.1 implements the v0.10 parsing rules for markdown headings and blank lines, and waterworks-ai 3.11.0 requires it. Streaming detection and the missing-FINDINGS retry are host behavior: the waterworks-ai reference implementation emits each verdict as a stream event as soon as its block completes, and makes one constrained follow-up call when FINDINGS is missing.*

## Trust Mode

Trust mode governs how much autonomy the agent layer operates with. The facility sets it, and only a person changes it. It never changes automatically or in response to a query.

There are four trust modes. They form a ladder, and each rung widens the loop in one specific, bounded way. What never changes on any rung: topology hard limits, the audit trail, and the requirement that Deadband validates a finding before any action path proceeds.

Trust mode governs destructive actions: the writes Deadband's destructive action threshold defines. Non-destructive operations, such as reading values, generating reports and sending notifications, never wait for approval in any mode.

### Dispatch

When an agent proposes a destructive action, the trust mode decides what happens to it. Dispatch is a pure function of the mode. For COLLABORATIVE it also needs one fact about the proposal: whether the proposed value sits inside the target's normal range.

| Mode | Disposition | What happens to the proposed action |
|:---|:---|:---|
| `ADVISORY` | recommend only | Presented to the operator as a recommendation. Never executed by the system. The operator acts through the plant's own controls. |
| `SUPERVISED` | intercept | Held pending until the operator approves or denies. Executes only on approval. |
| `COLLABORATIVE` | auto-approve in range, intercept outside it | Executes without approval when the value is inside the target's normal range. Otherwise held for approval, exactly as in SUPERVISED. |
| `AUTONOMOUS` | auto-approve | Executes within topology write permissions and hard limits without per-action approval. The operator is notified. |

fieldworks-core implements this dispatch in `fieldworks.trust`: `TrustMode` names the modes and `resolve_disposition()` returns the disposition. The host supplies two things:

- **The active mode.** The host reads it from topology.yaml's `facility.trust_mode` at startup (see Trust mode configuration below) and passes it in.
- **The normal-range verdict, in COLLABORATIVE.** The host decides whether the proposed value falls inside the target attribute's `normal_range` from topology.yaml and passes the answer in. Dispatch refuses to guess. A COLLABORATIVE dispatch without that answer is an error, because defaulting either way would hide a real decision.

Acting on the disposition stays the host's job: holding the intercept, presenting the recommendation, executing the approved write and notifying the operator. The Propose/Approve/Execute Primitive below defines the intercept.

An auto-approved action is logged as an approved action with the same fidelity as one an operator approved. The record shows the disposition, so a reader can always tell an operator's approval from the mode's. It does so through three fields every action record carries:

| Who decided | `decision` | `operator_id` | `auth_method` |
|:---|:---|:---|:---|
| A person, through their own account | `approved`, `denied` or `timed_out` | The person's id | `user` |
| A person, through a shared credential | `approved`, `denied` or `timed_out` | The credential's documented value, e.g. `shared-token` | `shared_credential` |
| Dispatch, AUTONOMOUS or COLLABORATIVE in range | `auto_approved` | `trust-mode:` and the mode, e.g. `trust-mode:autonomous` | `trust_mode` |
| Dispatch, ADVISORY | `recommended` | `trust-mode:advisory` | `trust_mode` |

A record still awaiting its decision carries `pending`. `auto_approved` and `recommended` appear only with `trust_mode`, and `trust_mode` appears only with them. Part I, Operator identity, defines the `operator_id` values. fieldworks-core checks these rules when it writes a record and refuses one that breaks them, and `fieldworks.trust.dispatch_approver()` returns the three fields for an action dispatch settled itself.

### Advisory

The system recommends. It never acts. Findings and proposed actions reach the operator with their supporting evidence, and the operator carries out any change through the plant's own control system.

- Diagnostic path runs without approval.

- Proposed actions are surfaced as recommendations, never executed.

- Millwright does not execute.

- Full audit trail, including every recommendation made.

Advisory suits a deployment where the system has no write path, or where the facility wants the system's judgment without giving it the controls.

### Supervised

Every destructive action requires operator approval. Deadband validates the finding and the operator sees it with a proposed action. Nothing executes until a human says yes.

- Diagnostic path runs without approval.

- Every destructive action requires explicit operator approval before execution.

- Millwright executes only on approved actions.

- Topology hard limits enforced.

- Full audit trail.

Supervised is the default. It suits initial deployment, unfamiliar facilities and any situation where an incorrect action is costly. It is also the right mode while operators are still building trust in the system.

### Collaborative

The operator confirms what is unusual. Writes that keep the target inside its normal range execute without confirmation. Writes that would take it outside the normal range wait for approval, as they would in Supervised.

- Diagnostic path runs without approval.

- Destructive actions inside the target's normal range execute without per-action approval.

- Destructive actions outside the normal range require explicit operator approval.

- Topology hard limits enforced. The normal range sits inside the hard limits, never in place of them.

- Full audit trail.

Collaborative is where most facilities will spend most of their deployment lifetime. Routine adjustments stop interrupting the operator, and anything outside normal operation still reaches a human first.

### Autonomous

Within topology-defined limits, Millwright executes without per-action approval. The operator is notified after execution. The system acts; the operator reviews.

- Diagnostic path runs without approval.

- Destructive actions within topology write permissions and hard limits execute without per-action approval.

- Operator is notified of autonomous actions in real time.

- Topology hard limits enforced. Always. Without exception.

- Full audit trail. Autonomous actions are logged as clearly as supervised ones.

Autonomous mode suits well-characterized facilities with high-confidence topology models and a track record of reliable system behavior. It is not the default. It is earned through demonstrated performance on the lower rungs.

> The trust mode ladder is explicitly modeled on the way experienced operators extend trust to new equipment or new personnel. You watch first. You supervise. You let routine work through as confidence grows. You step back when the track record warrants it. The system earns autonomy. It is not granted by default.

### Changing trust mode

A trust mode change is a deliberate act by a named person. Every change is recorded in the compliance audit log as a `trust_mode_changed` event carrying the previous mode, the new mode, who made the change and the session, if any. If an operator moves a deployment to AUTONOMOUS and something happens, the record shows when and by whom the mode was set. fieldworks-core provides this record as `fieldworks.trust.log_mode_change()`.

### Trust mode configuration

Trust mode belongs to the facility, so it lives in topology.yaml beside the facility's other settings: `facility.trust_mode`, `facility.trust_mode_notes` and `facility.autonomous_notify_channel` (Part II, `facility`). A facility that names no mode runs SUPERVISED. An AUTONOMOUS facility must name the channel that notifies operators of each autonomous action, and the topology validator rejects one that doesn't.

```yaml
facility:
  site_id: wtp-riverside-01
  trust_mode: collaborative
  trust_mode_notes: >
    Elevated from supervised 2026-04-01 after a 90-day supervised
    evaluation. Reviewed and approved by the plant manager.
```

The host reads the mode at startup and passes it to dispatch. Before it handles any query, it writes a `trust_mode_configured` record to the compliance audit log:

```json
{
  "ts": "2026-06-02T16:00:00.000000+00:00",
  "event": "trust_mode_configured",
  "trust_mode": "COLLABORATIVE",
  "trust_mode_notes": "Elevated from supervised 2026-04-01 after a 90-day supervised evaluation. Reviewed and approved by the plant manager.",
  "autonomous_notify_channel": null,
  "site_id": "wtp-riverside-01"
}
```

A mode edited in topology.yaml between restarts never passes through a `trust_mode_changed` event. The startup records show it instead: consecutive `trust_mode_configured` records with different modes mark the change. fieldworks-core reads the fields in `fieldworks.topology`, converts the mode with `fieldworks.trust.TrustMode.parse()` and writes the startup record with `fieldworks.trust.log_mode_configured()`.

## The Audit Trail

The audit trail is not a feature. It is infrastructure. It is as foundational to FieldWorks as the protocol layer. A deployment without a functioning audit trail is not a FieldWorks deployment.

Every session is logged from first query to final response. Every tool call and it result is logged. Every agent dispatch is attributed. Every operator approval or denial is logged. Every Millwright execution is logged. Every trust mode configuration is logged on startup. The log is append-only. It cannot be edited. It cannot be cleared by any agent.

### The audit-mcp server

The audit trail is implemented by the audit-mcp server, a required component of every FieldWorks deployment. It exposes a write-only logging interface to the agent layer and a read interface for compliance review and operator inspection.

The audit-mcp server is not optional. The agent layer will not operate without it. Cascade verifies audit-mcp availability at startup and refuses to proceed if it is unreachable.

- Append-only. No agent can modify or delete existing log entries.

- Structured JSONL. One record per line, one file per deployment. Human-readable and machine-parseable.

- Timestamped. Every entry carries a UTC timestamp with millisecond precision.

- Attributed. Every entry carries the agent that produced it and, where applicable, the operator identity.

- Durable. The audit-mcp server persists logs to disk. In-memory-only deployments are not conformant.

### Audit record schema

Every record in the audit log is a JSON object on a single line. The schema has two tiers. Fields that every conformant FieldWorks deployment produces today and fields that are planned additions as the framework matures. As the action path is implemented and the agent layer formalizes, the planned fields become standard fields and the distinction disappears.

Current fields produced by every conformant deployment.

| Field | Type | Required | Description |
|:---|:---|:---|:---|
| `ts` | string | yes | ISO 8601 UTC timestamp with microsecond precision. e.g. 2026-06-02T16:03:49.728265+00:00 |
| `event` | string | yes | Event type. One of session_start, tool_call, tool_result, response, incident. See event types below |
| `session_id` | string | yes | UUID. Groups all records from a single query session. Set at session_start and propagated to all records in the session. |
| `specialist` | string | no | The specialist agent that produced this record. One of historian, cascade, deadband, millwright or any process area id defined in topology.yaml. Present on tool_call and tool_result records in multi-agent deployments |
| `model` | string | no | Model identifier. Present on session_start. Format: mode/model-name, e.g. multi/claude-sonnet-4-6 |

Planned fields added as the framework matures.

| Field | Type | Required | Description |
|:---|:---|:---|:---|
| `event_id` | string | yes | UUID. Unique identifier for this audit record. |
| `process_area_id` | string | no | Relevant process area, if applicable. |
| `equipment_instance_id` | string | no | Relevant equipment instance, if applicable. |
| `operator_id` | string | no | The principal that approved the action, following the rules in Part I, Operator identity. Present for approval events and write executions. |
| `auth_method` | string | no | How the deployment established `operator_id`. One of `user` (a person's own account), `shared_credential` (a credential several people hold), or `trust_mode` (trust-mode dispatch approved without a person). Present whenever `operator_id` is. |
| `trust_mode` | string | yes | Trust mode active at the time of this event. |

> The two tiers will merge as the framework develops. A deployment running only the diagnostic path today produces the current fields. When the action path is built, trust_mode, operator_id and auth_method become standard fields on the relevant records. Existing log consumers will not break. The schema is additive.

### Event types

**session_start**

Logged once per session when Cascade receives an operator query. Contains the full user message and model identifier.

```json
{
  "ts": "2026-06-02T16:03:49.728265+00:00",
  "event": "session_start",
  "session_id": "fd01fb5e-67b1-4528-83bc-ceea3857ac4f",
  "model": "multi/claude-sonnet-4-6",
  "user_message": "give me a health overview of the plant"
}
```

**tool_call**

Logged each time a specialist calls a tool through the aggregator. In multi-agent mode, multiple tool_call records with different specialist value may share the same timestamp. This indicates parallel fan-out across specialists.

```json
{
  "ts": "2026-06-02T16:03:51.678591+00:00",
  "event": "tool_call",
  "session_id": "fd01fb5e-67b1-4528-83bc-ceea3857ac4f",
  "tool": "mqtt__get_full_topic_tree",
  "args": {},
  "specialist": "treatment"
}
```

> Parallel tool_call records with nearly identical timestamps and different specialist values are the audit trail signature of multi-agent fan-out. Three specialists dispatched simultaneously produce three tool_call records within milliseconds of each other.
**tool_result**

Logged when a tool call returns. Paired with the preceding tool_call by session_id and tool name. Contains the full result payload returned by the protocol adapter or historian.

```json
{
  "ts": "2026-06-02T16:03:51.805003+00:00",
  "event": "tool_result",
  "session_id": "fd01fb5e-67b1-4528-83bc-ceea3857ac4f",
  "tool": "mqtt__get_full_topic_tree",
  "result": "Plant\n  WTP\n    Pump\n      ...",
  "specialist": "distribution"
}
```

**response**

Logged once per session when Cascade returns the synthesized response to the operator. Contains the full response text. This is the closing record of a session’s diagnostic path.

```json
{
  "ts": "2026-06-02T16:04:30.735441+00:00",
  "event": "response",
  "session_id": "fd01fb5e-67b1-4528-83bc-ceea3857ac4f",
  "text": "# Plant Health Overview..."
}
```

### The incident record

In addition to the session log, FieldWorks maintains a separate incident index. Each session that produces a finding of diagnostic significance generates an incident record. The incident record is a summary artifact. It provides a high-level index of what was found, on which equipment, at what confidence, without requiring a reader to parse the full session log.

| Field | Type | Required | Description |
|:---|:---|:---|:---|
| `session_id` | string | yes | References the full session log for this incident. |
| `ts` | string | yes | Timestamp of the session that produced this incident. |
| `user_question` | string | yes | The operator query that initiated the session. |
| `equipment` | string | no | Comma-separated list of the equipment instance IDs the session examined, including every affected one. Empty if none is known. |
| `affected_units` | string | no | Comma-separated list of the equipment instance IDs the session found a problem on: the usable affected units (see Verdict Blocks) of all its findings that are not Normal, each listed once. Left out if there are none. |
| `status` | string | yes | Diagnostic outcome: the verdict's status in its canonical spelling (see Verdict Blocks). One of `Normal`, `Anomaly Detected`, `Fault Detected`. |
| `confidence` | number | yes | The FINDINGS confidence, from 0.0 to 1.0. Reflects the certainty of the finding given instrumentation quality and pattern match strength. |
| `mode` | string | yes | Agent mode that produced the finding. One of single, multi. |

```json
{
  "incidents": [
    {
      "session_id": "fd01fb5e-67b1-4528-83bc-ceea3857ac4f",
      "ts": "2026-06-02T16:03:49.728265+00:00",
      "user_question": "give me a health overview of the plant",
      "equipment": "Chlorine_01,UV_01,RawWater_02,HighService_02",
      "affected_units": "Chlorine_01,UV_01",
      "status": "Anomaly Detected",
      "confidence": 0.78,
      "mode": "multi"
    }
  ]
}
```

A session examines a unit when it reads the unit's current values or history, by any call, including one that reads many units at once. `equipment` always includes every unit in `affected_units`.

A record without `affected_units` doesn't say which units were affected. Either no finding named usable units, or the record is older than the field. A list can also be incomplete, because one finding of several may not have named its units. A reader must not take a missing field, or a unit's absence from the list, as proof that the unit was healthy. The session log holds the findings themselves.

A host doesn't rewrite existing records to add the field. They are part of the audit trail.

### Reading a multi-agent session

The following is an abbreviated audit log from a real multi-agent session against the waterworks-ai reference deployment. It illustrates how the parallel fan-out pattern appears in the log and how a session flows from query receipt through specialist dispatch to synthesized response.

The full session spans from 16:03:49 to 16:04:30. 41 seconds from query to synthesized response covering four specialists, multiple InfluxDB queries and cross-system correlation across 33 process data points.

### Relationship to the waterworks-ai reference implementation

The waterworks-ai reference implementation uses the audit format defined in this section. It is a single-file JSONL log appended to on every session event, with a companion incidents index updated on every session that produces a diagnostic finding.

The field names and structure defined here are the authoritative contract. waterworks-ai's incident records follow the rules for `equipment` and `affected_units` as of 3.11.0. Some of its sessions don't write a record yet (see Compatibility in Versioning). Deployments building on FieldWorks should use the same format.

> A note on evolution: the current audit format captures the diagnostic path fully. The action path fields — operator_id, approval events, Millwright write confirmations — will be added as the action path is implemented in the framework. The schema is additive; existing log consumers will not break when new event types are added.

### Compliance and retention

The audit trail is the primary compliance artifact for FieldWorks deployments. It provides a complete record of what the AI observed, what it concluded, what it recommended, what the operator decided, and what was executed. This record satisfies audit requirements for process safety management, environmental compliance, and operational excellence programs.

Log files are append-only and must not be modified after writing.

Retention period is deployment-specific and should be defined in the facility's data governance policy. Minimum recommended retention is 90 days.

Log files should be backed up to a separate storage location on a schedule consistent with the facility's data protection requirements.

The incidents index provides a human-readable summary for compliance review without requiring access to the full session logs.

Session logs contain full tool results including raw process data. Access to session logs should be restricted to authorized personnel consistent with the facility's data access policy.

## The Propose/Approve/Execute Primitive

The Trust Mode section above defines when a proposed action is intercepted: always in SUPERVISED, outside the normal range in COLLABORATIVE. This section defines the framework-level primitive that makes that interception enforceable rather than aspirational.

Prior to this primitive, the propose/approve/execute pattern existed only as an application-specific implementation inside the waterworks-ai reference application. A real, working pattern, but not a reusable contract any other deployment could build against. This section extracts that pattern into fieldworks-core.

> This is the same category of work as extracting SpecialistMemory and the other memory-layer types into the framework. The primitive was first defined in v0.2 as a new contract, not a description of long-standing behavior.

### How it works

An agent that wants to change something in the physical process does not call a write tool directly. Instead, it proposes the type of action, the target, the proposed value and its rationale. The host application intercepts that proposal before it reaches the underlying MCP server, holds it in a pending state and presents it to the operator.

Nothing executes until the operator responds. An approval releases the proposal for execution. A denial closes it. Either way, the decision is recorded with the same fidelity. A denial is not a lesser event than an approval. It is the operator's judgment being exercised exactly as the architecture intends and the audit trail treats it accordingly.

The agent proposes. It never writes directly to the protocol layer.

The host application owns how the proposal reaches the operator either with a UI dialog, a notification or a polling endpoint. The framework does not prescribe transport.

An approval and a denial are recorded as equally complete, equally detailed events.

Every proposal, and every decision made on it, is logged to the audit trail with the same rigor described above.

### What the framework provides, what the host provides

The framework owns the shape of a proposal, the mechanism for holding it pending and the audit record it produces. The host application owns transport, how the proposal tool is named alongside its other tools and how the agent loop calls into the mechanism.

**Framework provides**: the proposal data shape, the pending-decision registry, the hash-chained audit log and the canonical tool definition a host can use rather than hand-rolling its own.

**Host provides**: the transport that carries a decision from operator to system, the namespacing of the proposal tool alongside the host's other tools and the wiring into its own agent loop.

This division mirrors the one in Part I between the protocol layer and the agent layer. The framework defines the contract. The deployment defines the plumbing around it.

### The audit record

Two records are kept, for two different purposes.

The compliance record is a hash-chained, append-only log, optionally encrypted, that can be verified for tampering by replaying the chain. This is the record that would be produced in response to a 21 CFR Part 11, FSMA or process safety management audit request. It is not a dashboard or a reporting tool. Its only job is to be a trustworthy, tamper-evident account of what was proposed and what was decided.

The operational record is a queryable log, kept separately, meant for day-to-day reporting and review. What got proposed this week, how often the operator approved versus denied, which equipment generates the most proposals. It is not the compliance record of truth. Conflating the two undersells the rigor the first one is built for and overstates the rigor the second one needs.

### Scope boundary

The intercept runs whenever trust-mode dispatch returns `intercept`: every destructive action in SUPERVISED, and every out-of-range action in COLLABORATIVE. The other dispositions never reach it. ADVISORY presents a recommendation and never proposes a write for approval. AUTONOMOUS, and COLLABORATIVE within the normal range, skip the hold and log the action with the same fidelity as an approved one.

> **IMPLEMENTATION STATUS**
>
> *fieldworks-core implements the intercept and dispatch for all four trust modes in `fieldworks.trust`. As of 1.6.0 it also reads `facility.trust_mode`, writes the `trust_mode_configured` startup record, and records and checks `auth_method` on every action event. The waterworks-ai reference application uses fieldworks-core 1.6.0 to check the `operator_id` and `auth_method` on every operator decision, and writes the startup record. As of 3.11.0 it dispatches every proposed action through `fieldworks.trust`, by the mode in topology.yaml. It honors SUPERVISED and ADVISORY. It runs COLLABORATIVE and AUTONOMOUS as SUPERVISED and tells the operator so. Holding an action for approval is still its own code, in `chat-ui/tool_dispatch.py` and `control.py`, and its action table is its own too.*
