# Review instructions

Use for every change before merge (`/code-review`, or any review pass). Tag each
finding with its pass.

## Passes

- **Consistency**: the change contradicts another Part, a table, or an example in the
  spec; a field, tool or error-code name differs from the one used elsewhere in the
  spec or in fieldworks-core's schema; a requirement is ambiguous enough that two
  implementations could both claim conformance and disagree.
- **Compatibility**: a change that would break a conformant implementation, adapter or
  topology.yaml is called out as breaking and planned for the right version
  (`spec/01-versioning.md`).
- **Release PRs**: Changelog entry, Version History row, "Current version" block and
  `README.md` version line all agree; every implementation status note names a released
  version.
- **Plan compliance**: the diff matches `docs/plans/gh-<n>-*.md` for the issue the PR
  closes. Unplanned sections changed, or "Proof" items not demonstrated, are Important.

## What Important means

Important: a contradiction, an ambiguous requirement, an unflagged breaking change, a
status note that claims an unshipped implementation, or a change that contradicts the
accepted plan. Wording, style and layout are Nits.

## Cap the nits

At most five nits; summarize the rest as a count.

## Do not report

`build/`, `archive/`, and broken relative links (verify.sh checks them).
