# swift-claw-evals

The experimental laboratory for [swift-claw](https://github.com/ivan-magda/swift-claw):
scheduled-learning benchmarks, frozen corpora, scorers, experiment controllers and the Swift
`claw-eval` harness. The daemon's scheduled-learning implementation and its product tests live in
`swift-claw`.

## Prepare the pinned runtime

Requirements: Git, Python 3.11+, [uv](https://docs.astral.sh/uv/), and Swift 6.3. Linux Swift builds
also need SQLite development headers (`libsqlite3-dev`). Swift lint requires SwiftLint 0.65.0.

```bash
git clone https://github.com/ivan-magda/swift-claw-evals.git
cd swift-claw-evals
python3 -B scripts/runtime.py prepare
swift build
swift test
```

For a local product repository, use `python3 -B scripts/runtime.py prepare --source ../swift-claw`.
This still checks out the exact product commit recorded in `runtime.lock.json`; local uncommitted
changes do not enter the experiment.

Preparation creates an ignored checkout at `.runtime/product` and generates the ignored root
`Package.swift` and `Package.resolved`. The generated package composes the laboratory targets with
the pinned product sources. Both compile in one SwiftPM package, preserving Swift's `package` access
without exposing a public SDK or tracking a second copy of the runtime. See
[the architecture](docs/ARCHITECTURE.md) for the repository boundary and pinning contract.

## Deterministic checks

After preparation, run from the repository root:

```bash
scripts/lint.sh
swift build
swift test
python3 -B scripts/runtime.py verify
python3 -B -m unittest discover -s scripts/tests -v
python3 -B -m unittest discover -s tools/page_change_freeze/tests -v
```

Source-preparation tooling also uses the pinned Python linter:

```bash
uv run --project experiments/scheduled-task-learning/scheduled-learning-v1 ruff format --check scripts/runtime.py scripts/tests
uv run --project experiments/scheduled-task-learning/scheduled-learning-v1 ruff check scripts/runtime.py scripts/tests
```

Each Python project below has its own `scripts/lint.sh` and `scripts/test.sh`; run them from that
project's directory. The scheduled-learning project also runs
`uv run python -B -m scheduled_learning_v1.conformance .`.

| Directory | Responsibility |
| --- | --- |
| `experiments/scheduled-task-learning/benchmark-core` | Canonical contracts and the Python reference reducer |
| `experiments/scheduled-task-learning/page-change` | Page-change corpus, scorer and historical experiment |
| `experiments/scheduled-task-learning/dependency-prioritization` | Dependency advisory corpus and ranking benchmark |
| `experiments/scheduled-task-learning/scheduled-learning-v1` | Generic learning experiment, replay and M3 fixtures |
| `tools/page_change_freeze` | Historical page experiment freeze, approval and recovery tooling |
| `Sources/ClawEvaluation`, `Sources/claw-eval` | Swift experiment harness and CLI |

CI runs deterministic checks with scripted providers. It performs no scored model calls and uses
no model credentials. Passing these checks establishes harness compatibility with the pinned
runtime; it does not establish learning efficacy or validate the daemon's complete persistence and
workflow implementation. Product checks remain in `swift-claw`.

## Historical experiments

The laboratory was extracted from [PR #166](https://github.com/ivan-magda/swift-claw/pull/166).
Historical manifests, approvals, corpora, results and the frozen binary retain their original bytes
and identities. Their one-repository source paths and approvals refer to the original experiment,
not a new run in this repository.

- Original product source: `816ba85d8edcfdf96c54958ae34af96e1504cae1`.
- Product archive tag: `archive/scheduled-learning-laboratory-2026-09-08`.
- Byte-exact laboratory import: `8a47a510b07326d968a6a0ff901ad6c3e498e1d5` in this repository.

[The import provenance](provenance/import.json) records the transferred file inventory and its
Git tree-entry digest.

To inspect or reproduce an original frozen source layout, check out the product archive tag in a
separate directory. Do not rewrite historical manifests or treat their owner approvals as approval
for new model calls. A new experiment requires a new freeze identifying both repository commits,
the built executable, dependency lock, toolchain, model configuration, corpus and scorer. The
imported freeze commands implement the historical one-repository protocols; this extraction does
not add a new protocol for scored runs from the composed checkout.

The archived M3 final report records an incomplete failed experiment. Moving it does not change
that outcome or create new evidence. See [repository architecture](docs/ARCHITECTURE.md#historical-evidence)
and the original protocols under `docs/research/`.

## Development

Read [AGENTS.md](AGENTS.md), [architecture](docs/ARCHITECTURE.md) and the complete
[testing guide](docs/TESTING.md) before changing a contract or test. The accepted production
[scheduled-learning algorithm](https://github.com/ivan-magda/swift-claw/blob/2464a9dabd83014fc4d0b71c4607d1d838ffcf19/docs/research/170-generic-scheduled-task-learning-algorithm.md)
and [architecture](https://github.com/ivan-magda/swift-claw/blob/main/docs/ARCHITECTURE.md) remain with
the product; inspect their versions in `.runtime/product` when reviewing a particular runtime pin.

[MIT](LICENSE) © Ivan Magda.
