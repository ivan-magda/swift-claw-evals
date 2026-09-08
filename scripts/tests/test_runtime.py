"""Exercise runtime preparation through its CLI with real, isolated Git repositories."""

import json
import shutil
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

SCRIPT = Path(__file__).resolve().parents[1] / "runtime.py"
TARGETS = (
    "ClawCore",
    "ClawAgent",
    "ClawAuth",
    "ClawHTTP",
    "ClawSubprocess",
    "ClawLLM",
    "ClawSecrets",
    "ClawTools",
    "ClawWorkspace",
    "ClawTestSupport",
    "ClawData",
)


def run(directory, *command):
    return subprocess.run(
        command, cwd=directory, capture_output=True, text=True, check=True
    )


def commit(directory):
    run(directory, "git", "add", ".")
    run(
        directory,
        "git",
        "-c",
        "user.name=Runtime Test",
        "-c",
        "user.email=test@example.invalid",
        "commit",
        "-qm",
        "fixture",
    )
    return run(directory, "git", "rev-parse", "HEAD").stdout.strip()


def write(root, relative, text):
    path = root / relative
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(text)


class RuntimeBindingTests(unittest.TestCase):
    def setUp(self):
        self.temporary = tempfile.TemporaryDirectory(prefix="claw-runtime-tests-")
        self.addCleanup(self.temporary.cleanup)
        self.root = Path(self.temporary.name)
        self.product = self.root / "product"
        self.evals = self.root / "evals"
        self.product.mkdir()
        self.evals.mkdir()
        run(self.product, "git", "init", "-q")
        run(self.evals, "git", "init", "-q")
        declarations = []
        for name in TARGETS:
            declarations.append(f'.target(name: "{name}")')
            code = (
                "package func productValue() -> Int { 7 }\n"
                if name == "ClawCore"
                else "// fixture\n"
            )
            write(self.product, f"Sources/{name}/{name}.swift", code)
        dependencies = []
        for package_name, module_name in (
            ("async-http-client", "AsyncHTTPClient"),
            ("swift-crypto", "Crypto"),
            ("swift-argument-parser", "ArgumentParser"),
        ):
            package = self.product / "Dependencies" / package_name
            dependencies.append(f".package(path: {json.dumps(str(package))})")
            write(
                package,
                "Package.swift",
                "// swift-tools-version: 6.1\nimport PackageDescription\n"
                f'let package = Package(name: "{package_name}", products: '
                f'[.library(name: "{module_name}", targets: ["{module_name}"])], '
                f'targets: [.target(name: "{module_name}")])\n',
            )
            write(package, f"Sources/{module_name}/Empty.swift", "// fixture\n")
        write(
            self.product,
            "Package.swift",
            "// swift-tools-version: 6.1\nimport PackageDescription\n"
            'let package = Package(name: "Product", dependencies: ['
            + ",".join(dependencies)
            + "], targets: ["
            + ",".join(declarations)
            + "])\n",
        )
        write(self.product, "Package.resolved", '{"pins": [], "version": 3}\n')
        write(self.product, ".gitignore", "Sources/ignored.swift\n")
        revision = commit(self.product)
        write(
            self.evals,
            "runtime.lock.json",
            json.dumps(
                {
                    "schema": "swift-claw-runtime-lock/v1",
                    "repository": "https://example.invalid/product.git",
                    "revision": revision,
                }
            ),
        )
        write(
            self.evals,
            ".gitignore",
            ".runtime/\n.build/\n.swiftpm/\nPackage.swift\nPackage.resolved\n",
        )
        write(self.evals, "scripts/runtime.py", SCRIPT.read_text())
        write(
            self.evals,
            "Sources/ClawEvaluation/Evaluation.swift",
            "import ClawCore\npublic func evaluatedValue() -> Int { productValue() }\n",
        )
        write(
            self.evals,
            "Sources/claw-eval/main.swift",
            "import ClawEvaluation\nprint(evaluatedValue())\n",
        )
        write(
            self.evals,
            "Tests/ClawEvaluationTests/EvaluationTests.swift",
            "import Testing\nimport ClawEvaluation\n@Test func value() { #expect(evaluatedValue() == 7) }\n",
        )
        commit(self.evals)

    def cli(self, *arguments):
        return subprocess.run(
            [sys.executable, str(self.evals / "scripts/runtime.py"), *arguments],
            cwd=self.evals,
            capture_output=True,
            text=True,
            check=False,
        )

    def prepare(self):
        result = self.cli("prepare", "--source", str(self.product))
        self.assertEqual(result.returncode, 0, result.stderr)
        return json.loads(result.stdout)

    def test_prepare_rejects_wrong_existing_revision_without_resetting_it(self):
        # given
        self.prepare()
        checkout = self.evals / ".runtime/product"
        write(checkout, "revision.txt", "another revision\n")
        changed_revision = commit(checkout)

        # when
        result = self.cli("prepare")

        # then
        self.assertNotEqual(result.returncode, 0)
        self.assertIn("revision mismatch", result.stderr)
        self.assertEqual(
            run(checkout, "git", "rev-parse", "HEAD").stdout.strip(), changed_revision
        )

    def test_prepare_rejects_tracked_and_ignored_source_changes(self):
        # given
        self.prepare()
        checkout = self.evals / ".runtime/product"
        tracked = checkout / "Sources/ClawCore/ClawCore.swift"
        original = tracked.read_text()
        for path in (tracked, checkout / "Sources/ignored.swift"):
            with self.subTest(source=path.name):
                path.write_text("package func injected() {}\n")

                # when
                result = self.cli("prepare")

                # then
                self.assertNotEqual(result.returncode, 0)
                self.assertIn("dirty", result.stderr)
                if path == tracked:
                    path.write_text(original)
                else:
                    path.unlink()

    @unittest.skipUnless(
        shutil.which("swift"),
        "Swift compiler is needed for the source composition check",
    )
    def test_generated_package_executes_package_scoped_product_code(self):
        # given
        identity = self.prepare()

        # when
        output = run(self.evals, "swift", "run", "claw-eval")
        verified = self.cli("verify")

        # then
        self.assertEqual(output.stdout.strip(), "7")
        self.assertEqual(verified.returncode, 0, verified.stderr)
        self.assertEqual(json.loads(verified.stdout)["product"], identity["product"])

    def test_verify_binds_uncommitted_eval_source_content(self):
        # given
        original = self.prepare()
        write(
            self.evals,
            "Sources/ClawEvaluation/Additional.swift",
            "// changed evaluation\n",
        )

        # when
        result = self.cli("verify")

        # then
        self.assertEqual(result.returncode, 0, result.stderr)
        changed = json.loads(result.stdout)
        self.assertEqual(changed["evals"]["revision"], original["evals"]["revision"])
        self.assertTrue(changed["evals"]["dirty"])
        self.assertNotEqual(
            changed["evals"]["source_sha256"], original["evals"]["source_sha256"]
        )

    def test_verify_rejects_generated_package_drift(self):
        # given
        self.prepare()
        for name in ("Package.swift", "Package.resolved"):
            with self.subTest(artifact=name):
                artifact = self.evals / name
                original = artifact.read_text()
                artifact.write_text(original + "\n")

                # when
                result = self.cli("verify")

                # then
                self.assertNotEqual(result.returncode, 0)
                self.assertIn(f"{name} differs", result.stderr)
                artifact.write_text(original)


if __name__ == "__main__":
    unittest.main()
