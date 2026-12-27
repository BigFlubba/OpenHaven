# Contributing

Issues and pull requests are welcome.

Open pull requests against `main`. Do not stack a PR on another feature branch.
Direct pushes to `main` are disabled by branch protection.

## Workflow policy

- **Branch → PR → checks → merge.** Work on short-lived branches
  (`feat/…`, `fix/…`, `chore/…`, `docs/…`, `ci/…`, `refactor/…`) and open a PR
  against `main`. All required checks must pass; PRs merge squash-only, so each
  PR lands as a single conventional commit.
- **Conventional commits.** PR titles and commit subjects must follow
  [Conventional Commits](https://www.conventionalcommits.org/) (`feat:`, `fix:`,
  `perf:`, `revert:`, `docs:`, `refactor:`, `style:`, `test:`, `build:`, `ci:`,
  `chore:`). A PR-title check enforces this on every pull request.
- **Required checks.** `backend`, `updater`, `flutter`, `lint`, `web`, `docker`,
  and the PR-title check must pass before merge. Two gates are path-restricted
  to save runner minutes and must pass on the PRs where they run: `ios` (iOS
  parity — runs on PRs/merges touching `app/**`, weekly, and manual dispatch)
  and `trust` (CA-trust store regression — runs on PRs/merges touching
  `backend/**`, `updater/**`, `scripts/**`).
- **SHA-pinned actions.** Every `uses:` in `.github/workflows/` is pinned to a
  full-length commit SHA (the repo requires this); Dependabot keeps them
  current.
- **Dependency updates** arrive as Dependabot PRs (see `.github/dependabot.yml`).
- **Releases are automated.** [release-please](https://github.com/googleapis/release-please)
  watches `main`: conventional commits accumulate into a `chore: release X.Y.Z`
  PR that updates `.release-please-manifest.json` and `CHANGELOG.md`; merging
  it cuts the `v*` GitHub Release. Do not hand-tag releases. Tester APKs
  (`apk-*` tags) are published independently by `apk.yml`.

Please:

1. Keep location data on the user's server — no analytics, crash reporters,
   or third-party SDKs that exfiltrate coordinates.
2. Match the existing Go / Flutter / TypeScript style in the tree you touch.
3. Do not commit secrets, `.env`, or APNs keys.

Report security issues privately — see [SECURITY.md](SECURITY.md).
