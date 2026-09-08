"""Runtime identities remain bound to the prepared product checkout."""

from __future__ import annotations

import tempfile
import unittest
from pathlib import Path

from scheduled_learning_v1.execution.task_configuration import (
    swift_runtime_identity,
    swift_system_prompt_source,
)

from tests.freeze.support import REAL_REPOSITORY_ROOT


class RuntimeIdentityTests(unittest.TestCase):
    def test_locked_checkout_requires_pinned_product_source(self) -> None:
        # given
        with tempfile.TemporaryDirectory() as temporary:
            repository = Path(temporary)
            legacy_source = swift_system_prompt_source(repository)
            legacy_source.parent.mkdir(parents=True)
            legacy_source.write_bytes(swift_system_prompt_source(REAL_REPOSITORY_ROOT).read_bytes())
            (repository / "runtime.lock.json").write_text("{}\n", encoding="utf-8")

            # when / then
            with self.assertRaises(FileNotFoundError):
                swift_runtime_identity(repository, repository / "results")
