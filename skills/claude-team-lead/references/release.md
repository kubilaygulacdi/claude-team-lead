# Release: `dev` → `main`

Only after the lead's explicit OK for this release.

1. Open a PR `dev` → `main` titled `release: vX.Y.Z` and merge it with a **merge commit** (`gh pr merge N --merge`), not a squash, so `main` keeps each squashed task commit.
2. Put an annotated tag on the merge commit and publish a GitHub Release with short notes and the deploy steps: `git tag -a vX.Y.Z <sha> -m "…"`, `git push origin vX.Y.Z`, `gh release create vX.Y.Z --verify-tag --title vX.Y.Z --notes "…"`.

**Version bump:** a fix → patch, a feature → minor, a DB migration (or another change the deploy must handle by hand) → major. The repo's own release rules win; record the rule in memory if the lead sets another one.
