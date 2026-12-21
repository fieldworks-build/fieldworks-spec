# fieldworks-spec

The FieldWorks Framework Specification: the normative contract for protocol adapters, plant topology, agent behavior, memory and multi-plant deployments. Source is Markdown in `spec/`, one file per Part in order (`NN-*.md`). `scripts/build-pdf.sh` renders it to PDF (pandoc → Typst; only uv needed). The look lives in `scripts/fieldworks.typ`, table widths in `scripts/table-widths.lua`.

## How work flows here

1. **Intent** is a GitHub issue: problem, outcome, constraints, open questions. Assignee = in progress; a merged PR with `Closes #N` = done.
2. **Plan** before writing. A normative change uses the `plan-change` skill, which writes `docs/plans/gh-<n>-<slug>.md`. A typo, broken link or wording fix that changes no requirement goes straight to a PR.
3. **Write** against the plan. If the text departs from it, update the plan file in the same commit.
4. **Verify**: `scripts/verify.sh` must end with `VERIFY OK`. Paste the output before calling anything done.
5. **Review** against `REVIEW.md` before merge.

**Contract changes cross repos.** The spec states a contract; fieldworks-core and fieldworks-adapters implement it; fieldworks-examples and waterworks-ai consume it. A plan names the implementing issues under "Other repos", and the text says what an implementation must do, never only what one implementation happens to do.

The skills and hooks come from the `dev-workflow` plugin, which `.claude/settings.json` enables. Install it once per machine: `claude plugin marketplace add smslavin/dev-workflow`, then `claude plugin install dev-workflow@dev-workflow`. Its hooks read `.claude/workflow.json`: `build/` (generated PDFs) and `archive/` (the released v0.1 and v0.2 PDFs) are never edited.

## Content PRs and release PRs

- **Content PRs** (`spec/<topic>`) change the Parts. They don't touch the changelog or version.
- **A release PR** (`spec/release-v<x.y>`) collects what merged since the last release: a Changelog entry in `spec/01-versioning.md` (one paragraph per Part changed), a Version History row, the "Current version" block, the version line in `README.md`, and implementation status notes. Then tag `v<x.y>`: CI builds the PDF and publishes the GitHub Release.
- **Version numbers follow `spec/01-versioning.md`**: major breaks a conformant implementation, minor is additive, patch changes no behavior. In v0.x a breaking change may ship as a minor release; the changelog says so.
- **Implementation status notes name a released version** ("fieldworks-core 1.6.0 implements …"). Never claim an implementation that hasn't shipped.

## Verify

```bash
scripts/verify.sh   # relative links and images resolve; the PDF builds as in CI
```

When a change touches tables, images or the Typst template, open `build/FieldWorks_Framework_Specification_vdev.pdf` and look: a build that succeeds can still split a table badly.
