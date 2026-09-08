# Runtime composition test intent

The CLI is exercised against real temporary Git repositories. Existing freeze tests protect
single-repository historical experiment admission; none exercise the new two-repository build.

| Risk and seam | Nearest existing test | Unique reachable mutant | Primary test |
| --- | --- | --- | --- |
| A managed checkout builds another revision, or preparation discards local work | Historical freeze source checks do not prepare a product checkout | Skip the HEAD comparison or silently reset the existing checkout | `test_prepare_rejects_wrong_existing_revision_without_resetting_it` |
| A pinned HEAD includes modified or extra ignored source bytes | Wrong-revision case has a clean working tree | Omit working-tree validation, or omit ignored-file inspection | `test_prepare_rejects_tracked_and_ignored_source_changes` |
| Swift compiles a detached imitation or loses package access across the repository boundary | Git rejection tests never invoke SwiftPM | Bind runtime targets to the wrong directory or turn the composition into a separate Swift dependency package | `test_generated_package_executes_package_scoped_product_code` |
| Two dirty eval trees report identical source identity | Compilation check uses committed eval sources | Report only HEAD or omit untracked source files from the digest | `test_verify_binds_uncommitted_eval_source_content` |
| Verification blesses altered build composition or resolved dependencies | Dirty product tests mutate the managed checkout, not the generated root | Independently omit generated-manifest or dependency-lock comparison | `test_verify_rejects_generated_package_drift` |

Redundancy pass: each row protects a separate external boundary or independently omitted check.
The compiler case skips when Swift is unavailable; all other tests use only Python and Git.
Assertions cover execution, refusal without resetting, and externally reported source identity;
they do not pin the manifest's formatting or implementation helper structure.
