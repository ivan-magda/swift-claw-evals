#!/usr/bin/env bash
# Runs replay-core tests with page-change's pinned Python toolchain.
set -euo pipefail
cd "$(dirname "$0")/.."

PYTHONDONTWRITEBYTECODE=1 uv run --project ../page-change python -B -m unittest discover -s tests -v
