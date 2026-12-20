# Versioning

This project follows [Semantic Versioning](https://semver.org/): `MAJOR.MINOR.PATCH`.

**Major** — breaking changes (incompatible data formats, dropped platform support).
**Minor** — new features added in a backwards-compatible manner.
**Patch** — backwards-compatible bug fixes.

The next version is proposed by `/prepare-release` and confirmed by the user; no other step changes the version.

## Release flow

Merging and releasing are separate steps.

- **Merge:** `/ship` appends one line per merged PR/MR under the single `## [Unreleased]` heading at the top of `docs/CHANGELOG.md`. It never writes a numbered heading or bumps the version file. Line grammar and tags: `skills/manage/ship/resources/changelog-tags.md`; `python3 scripts/changelog/changelog.py lint docs/CHANGELOG.md` checks it, in CI too.
- **Format marker:** the lint applies only to a CHANGELOG that contains the line `<!-- changelog-format: yab-1 -->` (above the first `---`, where `/onboard` keeps it for new projects; a marker below it does not count, and a second marker is a finding). Without it, `lint` prints a one-line notice and passes, so a CHANGELOG that predates this format keeps CI green; `/ship` and `/prepare-release` relay the notice. To opt in, rewrite the `[Unreleased]` lines in the grammar and add the marker; released sections stay as they are.
- **Semver mark:** every `[user]`/`[app]` line ends with `MAJOR`, `MINOR` or `PATCH`, the step that change needs on its own (rules above). `/ship` proposes it and the user confirms it.
- **Flags:** when the project records a feature-flag tool (`skill_router.toml` `[tools].feature_flags` is not `none`), a line also names the flags that switch its feature on and off.
- **Release:** `/prepare-release` selects the `[user]`/`[app]` lines to release, proposes the next version from the highest mark among them (MAJOR > MINOR > PATCH), moves them with the other `[Unreleased]` lines under a new `## [X.Y.Z] — YYYY-MM-DD` heading with its release notes, bumps the version file, tags `vX.Y.Z`, starts the release job if one is recorded and switches the selected flags on. Deselected lines stay in `[Unreleased]` for the next release. The release notes are committed under the heading as `### Release notes`, so a release job reads them from the tagged commit with `python3 scripts/changelog/changelog.py notes docs/CHANGELOG.md X.Y.Z`. The release job and the gate location are recorded in `skill_router.toml` `[release]` (`skills/shared/project-config.md`, Release). On a protected default branch the release commit goes through a `release/vX.Y.Z` PR/MR that the user merges; the tag is then put on the merged commit.
- **Version gate:** the minimum app version at which a feature flag can take effect, kept in the project's own record. `/prepare-release` adds one for each selected flagged feature, so a flag switched on in the flag tool has no effect on older builds that don't contain the feature.

**This project's setup (CheL-175).** `[release].job` is `none` because pushing `vX.Y.Z` itself starts `.github/workflows/release-ios.yml`, so after `/prepare-release` pushes the tag, watch the run with `gh run list --workflow "iOS release"`. `[release].version_gates` is `none` and lines carry no `flags:`: the kill-switches default on and are switched off in Firebase by the owner (`docs/ARCHITECTURE.md`, Kill-switches), with `min_version` set by hand. `vX.Y.Z-dryrun.N` tags rehearse the release checks and skip the upload. Never push a `v*` tag by hand, including to backfill past releases: each one starts a TestFlight build.

## CI/CD

`package.json`'s `version` field is the single source of truth for the
app's version name (`CFBundleShortVersionString` on iOS). CI only ever
*reads* it — it never bumps it, and never invents a version of its own. Only
`/prepare-release` changes it.

**PR validation** (`.github/workflows/pr-validation.yml`) runs on every pull
request: lint, typecheck, unit tests, script contract tests, a workflow-YAML
lint pass. No credentials involved. The unsigned iOS simulator build
(`.github/workflows/ios-build.yml`, ~20 min) runs on pushes to `main` that touch
iOS/native paths, and by `workflow_dispatch` on any branch — not on PRs (CheL-115).

**Android scenarios** (`.github/workflows/scenarios-android.yml`) runs the
Android-tagged Maestro suite on a Linux emulator for pushes
to `main` that touch app-affecting paths, and via `workflow_dispatch`.
Informational, not a required check. It builds a scenario build with a dummy Firebase
config (CheL-147), so it needs no Firebase secret; its only credential is the optional
`GIST_TOKEN` secret, used on `main` pushes to update the README badge. See `docs/SCENARIOS.md`'s
"CI (Android, CheL-100)".

**iOS release** (`.github/workflows/release-ios.yml`) runs when `/prepare-release`
pushes a `vX.Y.Z` tag (see "Release flow" above); a push to `main` never starts it. A
`resolve` job (`scripts/ci/release_tag.py`) accepts only `vX.Y.Z` or `vX.Y.Z-dryrun.N`,
requires `X.Y.Z` to equal `package.json`'s `version`, and requires a `## [X.Y.Z]` section
in `docs/CHANGELOG.md`. For a real release it also requires the tagged commit to be on
`origin/main`, so a tag pushed on any other commit never reaches the signing secrets.
Any mismatch fails the job with a one-line reason and builds nothing. A `-dryrun.N` tag
passes `resolve` from any commit, reports the main check as a notice, and skips the upload, to rehearse the checks without a build.

The workflow can also be re-run on an existing tag (`workflow_dispatch`, e.g.
`gh workflow run "iOS release" --ref vX.Y.Z`); a branch ref fails in `resolve`.

When `resolve` passes, a second job builds a signed Release archive via
Fastlane (`fastlane/Fastfile`, `beta` lane) and uploads it to TestFlight for
internal testing only — no App Store submission happens automatically.
**Promoting a TestFlight build to public App Store review is always a
manual, deliberate action taken directly in App Store Connect.**

The iOS build number (`CFBundleVersion`) is derived by CI as the GitHub
Actions run number (`github.run_number`) at build time — it is never
committed. This is strictly monotonic per repository and needs no state
file or App Store Connect lookup to stay unique and increasing.

Required GitHub Actions secrets for the release job: `APP_STORE_CONNECT_API_KEY_ID`,
`APP_STORE_CONNECT_API_ISSUER_ID`, `APP_STORE_CONNECT_API_KEY_P8`,
`IOS_DIST_CERTIFICATE_P12`, `IOS_DIST_CERTIFICATE_PASSWORD`,
`IOS_PROVISIONING_PROFILE`, `IOS_TEAM_ID`. These are manual, out-of-band
setup — no agent or workflow can provision them.

**Scenario build guard (CheL-147).** The Maestro suite runs against a scenario build
(`CHECKLISTER_SCENARIO_BUILD=1`, stubbed Firebase) and never ships. Three checks keep it
out of a release: the `scenario-stripping` job in PR validation bundles a normal build and
fails if the `checklister-scenario-build-marker` string is present (and bundles a scenario
build to prove the check can fail); the Fastlane `beta` lane refuses to build while
`CHECKLISTER_SCENARIO_BUILD` is set; and it runs
`scripts/ci/check_scenario_bundle.py --expect absent` on the archive after `gym`. The
scenario workflows use dummy Firebase configs (`scripts/scenarios/firebase/`), so they read
no Firebase secret.

The Firebase config files are not committed (CheL-126). Two workflows (the
iOS simulator build, iOS release) recreate them with
`scripts/ci/write_firebase_config.py` from two base64-encoded secrets,
`GOOGLE_SERVICE_INFO_PLIST_B64` and `GOOGLE_SERVICES_JSON_B64`, and fail if a
secret is missing or belongs to another app. Forks get no
secrets, so those jobs fail there. To (re)create a secret:

```
gh secret set GOOGLE_SERVICE_INFO_PLIST_B64 < <(base64 -i GoogleService-Info.plist)
gh secret set GOOGLE_SERVICES_JSON_B64 < <(base64 -i google-services.json)
```

<!-- Describe your CI/CD pipeline here. -->
