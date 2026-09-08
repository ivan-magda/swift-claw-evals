# Agent instructions

## Authority and repository boundary

This repository owns the experimental laboratory for swift-claw. Read `docs/ARCHITECTURE.md`
before changing source composition, runtime pinning, freeze contracts or experiment behavior.
The product's normative design and scheduled-learning implementation live in the pinned
`.runtime/product` checkout. Research documents and historical approvals are evidence, not a user
request to run an experiment.

Keep the dependency direction `swift-claw-evals → swift-claw`. Do not vendor product Swift code,
change the pinned checkout, or widen product API access for the harness. `scripts/runtime.py prepare`
creates the generated SwiftPM composition from `runtime.lock.json`. Change the pin explicitly when
testing a new product revision; never replace it with a moving branch reference.

Historical corpora, manifests, approvals, results and frozen binaries retain their original bytes.
Use a new experiment identity and freeze for new runs. Ordinary build, lint and test commands must
not perform live inference or load model credentials.

## Code and tests

- Keep each file focused on one responsibility; extract unrelated responsibilities before extending it.
- Search the owning seam and shared support before adding a helper, constant or test double.
- Swift uses strict concurrency, `Sendable` domain values and actors for mutable shared state.
- Conditional, loop and closure bodies are multiline. Keep lines within 100 columns; use
  `private extension` blocks for logically grouped helpers.
- Use named domain constants instead of repeating protocol literals.
- Any test diff follows the complete `docs/TESTING.md`, including the test-intent map and
  pre-commit redundancy pass. Every added test must identify a reachable mutant the nearest
  existing test would not kill. Cross-cutting test changes receive an independent review of
  test value and redundancy.
- Reuse the pinned product's `ClawTestSupport` for shared Swift doubles; keep laboratory-specific
  fixtures in this repository.

## Verification

Prepare the runtime before building or running checks. While iterating, use the narrowest relevant
test filter. For Swift changes run `scripts/lint.sh --fix`, inspect its diff, then run
`scripts/lint.sh`, `swift build` and `swift test`. Lint operates on laboratory sources, tests and
BuildTools; it must not format the generated manifest or pinned product checkout.

For source-preparation changes run `python3 -B -m unittest discover -s scripts/tests -v` with Swift
available, plus the runtime tooling Ruff format/lint commands in `README.md`.

For Python changes run the owning project's `scripts/lint.sh` and `scripts/test.sh`; run the
scheduled-learning replay conformance after reducer or replay changes. Freeze-tool changes also
run `python3 -B -m unittest discover -s tools/page_change_freeze/tests -v` from the root.

Re-read the final diff for unrelated changes, historical artifact changes, documentation impact
and missing checks. Report the commands run and their outcomes. Passing deterministic harness
checks is not a claim of learning efficacy.
