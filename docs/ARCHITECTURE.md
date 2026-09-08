# Laboratory architecture

This is the accepted repository boundary and execution contract for `swift-claw-evals`.
The [product architecture](https://github.com/ivan-magda/swift-claw/blob/main/docs/ARCHITECTURE.md)
defines daemon behavior. For a particular experiment, read that specification at the product commit
recorded in `runtime.lock.json`.

## Ownership

`swift-claw` owns the daemon, its actual scheduled-learning workflow, persistence, runtime, providers,
policy and product tests. `swift-claw-evals` owns experimental controllers, the Python reference
reducer, benchmark corpora, gold, scorers, experimental prompts, reports, freeze tooling and their
tests. `ClawEvaluation` and `claw-eval` belong entirely to the laboratory.

The product builds and tests without this repository or Python. The laboratory consumes a precise
product version. No product target depends on this repository.

## Swift source composition

`runtime.lock.json` pins the product repository and exact Git commit. `scripts/runtime.py prepare`
checks out that revision under ignored `.runtime/product` and generates the ignored root
`Package.swift` and `Package.resolved` from the product manifest and laboratory target definitions.
The prepared product checkout must be clean and match the pin. A local `--source` repository is a
source of Git objects, not an override of the pinned revision or an overlay of local edits.

```text
swift-claw-evals
  runtime.lock.json ──► exact swift-claw commit
  generated SwiftPM package
    ├─ ClawEvaluation + claw-eval + laboratory tests
    └─ product targets from .runtime/product/Sources
```

The composed targets share one Swift package identity. This deliberately preserves the existing
`package` access used by the harness without turning internal runtime configuration into public
API. Product sources are read from the pinned checkout and are never tracked as laboratory code.
The generated manifest is a disposable build input; edit the composition script or product pin,
then prepare again. Root lint must not modify the generated manifest or product checkout.

Pin updates are explicit reviewable changes. Preparation never resets an existing product checkout;
use a fresh laboratory checkout for a changed pin. Run preparation, Swift lint/build/tests and affected
Python checks for the new pin, then `python3 -B scripts/runtime.py verify`. Verification reports both
repository identities, laboratory dirty state and source digest, and the generated manifest digest.
It is source-binding evidence, not experiment approval. Compatibility is established for that exact revision; the external
harness is not a stable public SDK. Product pull requests can be evaluated by pinning their commit
in a laboratory change without altering the ordinary product build or test workflow.

## What the checks establish

The Swift harness executes the real pinned `AgentRuntime` and provider implementations with
laboratory configuration. The Python reference reducer is a research implementation. Harness
checks do not execute every daemon learning coordinator or GRDB transaction; product tests own
those contracts. Passing a benchmark or replay does not by itself prove the complete production
workflow correct.

Deterministic CI has no model credentials and starts no live inference. It runs the Swift harness
tests, Python lint/tests, replay conformance and freeze-tool tests. Runtime preparation may fetch
the pinned public repository and build tools may fetch their locked dependencies. Scripted provider
calls and local process fixtures remain deterministic.

For a new scored experiment, record the exact product SHA, laboratory SHA, executable digest,
Swift toolchain, dependency lock, model configuration, data and scorer versions in its new freeze.
Historical approvals cannot authorize that new run. The imported freeze tooling implements the
historical one-repository protocols. A new freeze protocol for scored runs against the composed
checkout is outside this extraction; `runtime.py verify` does not supply that authorization or freeze.

## Historical evidence

The original one-repository experiment is preserved in `swift-claw` at
`archive/scheduled-learning-laboratory-2026-09-08`, commit
`816ba85d8edcfdf96c54958ae34af96e1504cae1`. The laboratory's initial import commit
`8a47a510b07326d968a6a0ff901ad6c3e498e1d5` preserves the transferred tracked files byte for byte.
Use the product archive tag when reproducing that original source closure.

The imported protocols, manifests, approvals, datasets, binary and results remain historical
artifacts. Their original `swift-claw` repository identities, paths, source hashes and approval URLs
are intentional. Do not rewrite them to describe the new repository or recompute their checksums
after the split. Working harness changes belong in subsequent commits and do not retroactively
validate old results.

The archived M3 final report has `status: incomplete_failed` and `m4_blocked: true`; this remains
evidence of the original outcome. Current deterministic checks establish source-composition and
harness compatibility only. A fresh efficacy claim requires a separately defined, frozen and
authorized experiment.
