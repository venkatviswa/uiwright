# Release

How a version goes from a green branch to a tag. CLAUDE.md §5 has the git flow; this file has the checklist.

## Versioning

Semantic versions. Branch `build/X.Y.Z-slug`, annotated tag `vX.Y.Z`, `main` fast-forwarded to the tag.

## Checklist

1. Every intent in the release is green on the full gate and its done-when is met; `ain close-intent` has recorded its commit in the intent ledger.
2. Every exit criterion in SPEC for this release has a test or recorded evidence.
3. ARCHITECTURE and TEST_PLAN checked against what was built; gaps listed in BUILD_PLAN "Known issues".
4. One code review of the release diff (`main...HEAD`); confirmed bugs fixed test-first in one commit.
5. Dependency audit clean, or each finding recorded with a reason in Known issues.
6. License review of new dependencies (ARCHITECTURE tech stack table).
7. The owner's acceptance check.
8. `ain release X.Y.Z --dry-run`, then `ain release X.Y.Z`: CHANGELOG Unreleased becomes the version and the ledger gets the tag.
9. Run the git commands `ain release` prints: commit, annotated tag, fast-forward `main`, push branch, tag and main.
10. Optional: `ain release X.Y.Z --notes | gh release create vX.Y.Z -F -`.

## Packaging

<!-- Project-specific: targets, signing, checksums, SBOM. -->

## Open items
