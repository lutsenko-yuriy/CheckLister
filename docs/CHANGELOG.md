# Changelog

A record of all versioned releases. For planned work and known issues, see @docs/BACKLOG.md.

<!-- changelog-format: yab-1 -->

---

<!-- Format examples, indented so they are not real headings. /ship appends one line per merged PR under the
     single ## [Unreleased] heading at the top (outside this comment; created after the first --- if absent):

    ## [Unreleased]
    - #N: <summary> (PR #M) [user] MINOR flags: <flag>
    - #N: <summary> (PR #M) [meta]

     /prepare-release moves the selected lines under a new release heading:

    ## [X.Y.Z] — YYYY-MM-DD

    ### Release notes
    - <plain-language bullet>

    ### Changes
    - #N: <summary> (PR #M) [user] MINOR flags: <flag>

     Grammar: skills/manage/ship/resources/changelog-tags.md. Check: python3 scripts/changelog/changelog.py lint docs/CHANGELOG.md
-->

## [Unreleased]
- CheL-175: the iOS TestFlight build now starts from a pushed `vX.Y.Z` tag made by `/prepare-release` instead of every push to `main`; `/ship` writes marked `[Unreleased]` lines and never bumps the version, the CHANGELOG uses the yab-1 format, and the release gate is gone (PR #176) [ci] [meta]

## [0.17.1] — 2026-11-08 (PR #171 merged)

### Fixed

- [app] CheL-170: iOS builds now declare `ITSAppUsesNonExemptEncryption = false` (the app only uses the encryption built into the OS), so TestFlight no longer asks the export-compliance question on every upload.
- [test] CheL-170: the Android and iOS persistence scenarios tap `'(.+, )?Scenario second'` instead of `.*Scenario second.*`, which since CheL-161 WU3 also matched the "Add photo to Scenario second" button and made the run-state assertion flaky.

## [0.17.0] — 2026-11-07 (PR #166 merged)

### Added

- [user] CheL-161: You can now attach photos to a checklist run. During a run, each item has a button to add a photo (take one or choose one from your library), and the run has its own Photos row for photos about the run as a whole. Tap a photo to see it full screen; during the run you can remove it.
- [user] CheL-161: Run history entries now open. A past run shows every item and whether it was checked, along with its photos. Runs finished before this version open with their name, date and item count, and a note that details weren't recorded.
- [wip] (PR #166) CheL-161 WU4: past runs (tappable history rows, a read-only run detail screen, the photo viewer without Remove, kill-switch gating). Fixes a run's second photo failing to save on Android and anchors the run-screen scenario taps; the Android and iOS photo flows are filled in.
- [meta] (PR #166) CheL-161 debrief: scenarios and tests run on CI rather than locally, a 1,000-line cap per work unit, dependency vetting before plan approval, QR blocks pasted in the reply, Maestro selector rules and a strict-mock code smell.
- [wip] (PR #165) CheL-161 WU3: photos on an active run. Each item has a button to add a photo (Take photo or Choose from library) that turns into a thumbnail once added, and a Photos row under the items holds run photos. A thumbnail opens a full-screen photo with Remove, which asks first. Denied camera access explains why and offers Open Settings; a missing camera or a failed save shows a message. Complete is disabled while a photo is being added. Everything follows the `photos` kill-switch and is translated to German, French and Russian. Past runs follow in WU4.
- [wip] (PR #164) CheL-161 WU2: photo lifecycle for runs: attaching a photo to an item or the run (one at a time; a result for a run that is already gone is discarded), removing it, deleting a run's photos when an unfinished run is discarded or replaced, a launch-time cleanup of leftover photo folders, and `photo_count` on `run_completed`. The picker and store are wired into the app; no screen shows photos yet, so the app looks the same.
- [wip] (PR #163) CheL-161 WU1: storage groundwork for photo attachments on runs: photo fields on runs and history entries, an app-private photo store, a camera/library picker with a scenario-build stand-in, the `photos` remote kill-switch, translated iOS camera and photo-library usage texts, and the `react-native-image-picker` and `react-native-file-access` libraries (both MIT). Nothing is wired into the screens yet; the app looks the same.
- [test] (PR #162) CheL-161 WU0: scenario stubs for photo attachments on runs (attach and view, discard, denied access, kill-switch off); they only answer the consent dialog until later work units fill them in. Also the plan's glossary terms, analytics entries and architecture notes; the app is unchanged.
- [meta] (PR #160) CheL-158 WU2: demo mode now renders links for the agent session: `demo.py render` prints issue, issue-comment and PR URLs bare on their own line and adds a QR code under the first one per work unit (needs the optional `qrencode`). The counted links are the `[demo].links` patterns in `skill_router.toml`, and the rules are in `skills/shared/demo-mode.md`. The app is unchanged.
- [wip] (PR #159) CheL-158 WU1: demo mode switch for agent sessions (`scripts/demo/demo.py on | off | status`), stored in the git common dir and re-announced by a `SessionStart` hook after startup, resume, clear and compaction; CI runs its tests on Python 3.9 and 3.12. Link rendering and QR codes follow in WU2; the app is unchanged.
- [meta] (PR #156) CheL-124: `.gitignore` no longer hides `skills/build/`; the `implement` skill is now tracked, with its `N/A-XX` placeholders, invalid `gh` command and missing git-safety include fixed.
- [ci] (PR #155) CheL-125: the notes and checkup Python tests now run in CI (`tests.yml`) on Python 3.9 and 3.12, like the onboard and skill_router suites.
- [meta] (PR #154) CheL-130: the glossary is split into one file per domain under `docs/glossary/` (checklists, runs, external links, analytics, settings, kill-switches, scenarios); `docs/GLOSSARY.md` stays as the index and holds the aliases table. Every term and definition is unchanged. `brief`, `ship`, `checkup`, `onboard` and the shared project config point at the new layout.
- [test] (PR #153) CheL-147 WU4: scenario builds record analytics events in an in-memory stub instead of sending them to Firebase, readable on a scenario-only events screen (`checklister://scenarios/analytics`, `analytics/clear`); the analytics flow now asserts that nothing is recorded without consent and that events are recorded after it. Together with WU1–WU3 the scenario suite no longer touches the production Firebase project; the shipped app is unchanged.
- [wip] (PR #152) CheL-147 WU3: scenario builds read kill-switch values from an in-memory stub, set by flows through `checklister://scenarios/kill-switch...` links (off included, with reset and an alert for malformed links); normal builds treat these links as unknown and ship none of the code. The Run history off-state and malformed-link flows now run on iOS and Android.
- [wip] (PR #151) CheL-147 WU2: scenario build plumbing — `npm run scenarios:build:{ios,android}` build with the scenario flag and a committed dummy Firebase config (real one restored on exit), `BuildConfig.SCENARIO_BUILD`, runners refuse a non-scenario install, and the Android scenarios workflow no longer needs `GOOGLE_SERVICES_JSON_B64`.
- [wip] (PR #150) CheL-147 WU1: build-time scenario flag (`CHECKLISTER_SCENARIO_BUILD`) with a bundle marker, plus guards: the TestFlight lane refuses the flag and checks the archive, and PR validation proves normal bundles are free of scenario code.
- [test] (PR #149) CheL-147 WU0: scenario stubs for the upcoming scenario build (Run history kill-switch off, malformed scenario links, recorded analytics events); they only answer the consent dialog until later work units fill them in.

## [0.16.0] — 2026-11-04 (PR #146 merged)

### Added

- [app] CheL-128: Run history can be switched off remotely from the Firebase console (`kill_switch_run_history`), with no release needed; debug builds get a Debug screen to override switches locally.
- [test] (PR #144) CheL-128 WU0: the settings scenario now asserts the debug icon is absent in Release builds, and `docs/SCENARIOS.md` notes that the scenario suite shares the real Firebase project's kill-switch values.
- [wip] (PR #145) CheL-128 WU1: Run history can now be switched off remotely. The Home row and the checklist header's history button follow the Firebase Remote Config parameter `kill_switch_run_history` (`{"enabled", "min_version"}`); a missing or malformed value leaves it on. The debug override screen follows in WU2.

## [0.15.0] — 2026-11-04 (PR #143 merged)

### Added

- [user] CheL-127: A new gear icon at the top right of the home screen opens Settings, where you can switch "Share anonymous usage data" on or off at any time. The change applies right away and is remembered on your device.
- [wip] (PR #142) CheL-127 WU1: a gear icon on the home screen opens a Settings screen with a "Share anonymous usage data" switch. Flipping it takes effect immediately and is remembered; switching on logs `analytics_consent_granted`, and the screen logs `screen_settings`. Run history still sits in the header until WU2.

### Changed

- [user] CheL-127: "Run history" has moved from the top of the home screen to a row at the bottom. It still appears only once you've completed a run.

## [0.14.0] — 2026-11-04 (PR #139 merged)

### Added

- [user] CheckLister now asks the first time you open it whether it may collect anonymous usage data. If you say no, nothing is collected.

### Changed

- [wip] (PR #138) CheL-126 WU2: the analytics consent choice is stored on the device and read before the app renders; allowing logs one `analytics_consent_granted` event. There is no dialog yet, so nothing asks and nothing is collected. Also: the CI Firebase secret decoder accepts line-wrapped base64.
- [meta] CheL-115 debrief: re-brief long-stale tickets before planning, and for "CI is slow" tickets start from the slowest check across all workflows.
- [ci] (PR #136) CheL-115: Android scenarios and the iOS simulator build now run on pushes to `main` (or by manual dispatch) instead of on every PR; the Release build uses parallel Gradle, a 4 GB heap and skips `lintVitalRelease` (build ~510s → ~360s). ccache was tried and dropped.
- [wip] (PR #135) CheL-126 WU1: Firebase Analytics SDK behind a consent gate that drops every event until consent is granted (nothing grants it yet, so nothing is collected). Collection, ad IDs and screen reporting are off natively; the Firebase config files come from GitHub secrets in CI.
- [test] (PR #134) CheL-126 WU0: Maestro stubs for the analytics consent dialog flow and its shared helper; catalogued the `analytics_consent_granted` event.
- [meta] (PR #131) Debrief CheL-128: dialog principles now say to use "newer"/"older" for app versions and to restate ambiguous ordering terms; added the CheL-128 knowledge note.
- [meta] (PR #129) Glossary terms for the Firebase analytics consent, Settings screen and kill-switch briefs (CheL-126/127/128).
- [wip] HAB-278 WU23: port YAB onboarding remote/README/CHANGELOG handling and skill_router fixes; session start reads [providers].pm (PR #123)
- [meta] (PR #122) HAB-278 WU15: README rewritten for CheckLister — Running it, Testing, Architecture and Claude Code onboarding sections replace the template README and its Placeholders table.
- [meta] (PR #121) HAB-278 WU14: /onboard output — skill_router.toml filled (pm = github, CheL prefix), docs/TECH_STACK.md written, CODE_STYLE Base standard extended to all 8 languages, .mcp.json removed.
- [meta] (PR #120) HAB-278 WU13: renamed knowledge notes to `CheL-N` (CHL-2/CHL-3 → CheL-88/CheL-93 after their shipping PRs), added missing `bookmarks:` frontmatter, moved `CODE_STYLE.md` into `docs/` with a `## Base standard` (TypeScript, Python, Shell), and replaced `N/A-XX` ticket placeholders with `CheL-XX`.
- [meta] (PR #119) HAB-278 WU12: port /onboard skill and onboarding gate from YAB; tests.yml CI workflow.

## [0.13.1] — 2026-10-02 (PR #118 merged)

### Changed

- [meta] #116: Root cause of the Android scenario truncation was the app, not Maestro: both add-on-Enter handlers read React state in `onSubmitEditing`, which Gboard's autocorrect (two native change events in the same millisecond as the submit) could leave stale or mid-replacement. They now use `event.nativeEvent.text`. Added a `CODE_STYLE.md` smell for the pattern, and `TROUBLESHOOT.md` now says to reproduce under artificial load before attributing a vanishing symptom to a degraded environment.
- [test] #104: Investigated Android equivalents for `checklist-persistence-restart-ios.yaml` and `run-gesture-ios.yaml`. Raised the persistence-restart flow's own drag swipe from `4000ms` to `8000ms` after reproducing the identical `activateAfterLongPress(200)` race CheL-105 WU2 fixed for `checklist-drag-reorder-ios.yaml` (10/10 clean on iOS). Android did not clear the race at the same bar (2/10 and 1/10 drag-order failures at 8000ms/12000ms respectively) and a much-more-frequent-than-documented cold-launch/relaunch race also surfaced (7/20 standalone runs) — both filed as their own investigation, #110; `checklist-persistence-restart-android.yaml` is not added by this ticket. Separately, confirmed an Android edge swipe produces the identical `usePreventRemove` dialog `run-exit-system-back-android.yaml`'s system-back-key path already covers, concluding `run-gesture-ios.yaml` needs no Android equivalent. No product/`src/` change.
- [test] #110: Fixed the Android cold-launch/relaunch assertion-timing race in `helpers/create-checklist.yaml` and `helpers/relaunch-and-open-checklist.yaml`, confirmed as a structural timing-margin issue (cold-start latency on the emulator averages ~5.5-10s with a tail to 13-16s, against Maestro's 7s `assertVisible` default) rather than rare flakiness. Both helpers now use `extendedWaitUntil` with a 20000ms timeout in place of a bare `assertVisible`. Verified 15/15 clean (60/60 cold-launch opportunities) on a standalone probe, versus the ~35% baseline. The drag-activation race half of #110 remains open — no available injection primitive (Maestro `swipe` or `adb input draganddrop`) can express the proposed long-press-then-move workaround; see `docs/knowledge/notes/110.md`. No product/`src/` change.
- [test] #110: Fixed the Android drag-activation-race half of #110, closing it out. `checklist-persistence-restart-android.yaml` (previously withheld by CheL-104 pending this investigation) now wraps its drag swipe (`duration: 8000`) and order assertions in Maestro's native `retry` command (`maxRetries: 3`), absorbing 8000ms's residual ~10-20% per-attempt failure rate. Verified 10/10 full-flow runs on `Pixel_5_API36` (drag succeeded on the first attempt every time), plus a separate stress test confirming the retry mechanism itself recovers correctly and doesn't corrupt state on a failed attempt. No product/`src/` change.
- [wip] #105 (WU1): Local iOS/Android scenario runners now accept a comma-separated device list and split the suite across them via Maestro's own `--udid`/`--shard-split`, restoring each device's own snapshot first — a real sharded iOS run measured a 41% wall-time reduction. Single-device invocation is unchanged. No product/`src/` change.
- [test] #105 (WU2): Re-probed `checklist-drag-reorder-ios.yaml`'s swipe duration now that CheL-98's coordinate fix is in place; lowered both swipes from `12000ms` to `8000ms` (10/10 clean at 8000ms, 9/10 failing at 4000ms — a 4000ms margin over the failure edge). No product/`src/` change.
- [test] #97: Local Android Maestro scenarios now capture and restore an app-data snapshot (`npm run scenarios:snapshot:android`) before every suite run, the same restore-before-run mechanism #34 added for iOS — via `adb root` + `tar` rather than `rsync`, since Android app-private storage isn't host-readable and this suite's Release build is never `run-as`-debuggable, and keyed by AVD name (not the port-based emulator serial) to avoid cross-AVD snapshot mix-ups. `run-history.yaml`/`run-history-discard.yaml` are now also tagged `android` (previously `ios`-only, promoted alongside the mechanism that isolates their persistent state) — see `docs/SCENARIOS.md`'s "Isolating persistent test data" section. No product/`src/` change.

### Fixed

- [user] #116: Fixed new items and checklist names sometimes being saved cut off, or without the keyboard's autocorrection, when added with the Enter key.
- [test] #98: `checklist-drag-reorder-ios.yaml`'s two drag swipes were unreliable — one swipe's fixed start coordinate (`48%`) missed the target drag-handle entirely on-device, and even once corrected both swipes could still lose a timing race against `react-native-reanimated-dnd`'s `activateAfterLongPress(200)` gesture activation. Corrected the coordinate and slowed both swipes to `duration: 12000`, verified 10/10 across an iPhone 17 and an iPhone 17 Pro simulator plus a full-suite pass. No `src/` change; the reported "Complete the checklist" tap-swallow symptom on `run-complete.yaml`/`run-history.yaml` remains open in #98, unreproduced.
- [wip] #92 (WU1): TestFlight's "What to Test" was silently dropped because `pilot` returned before Apple finished processing the build — `skip_waiting_for_build_processing` is removed so the changelog actually sets, and the `testflight` job now has a `timeout-minutes: 45` safety net in case a stuck previous build's "Processing" state makes the wait hang (fastlane/fastlane#6069).
- [meta] #92 (WU3): The app version now only bumps for a `[user]`/`[app]` CHANGELOG entry — every other tag files under `## [Unreleased]` instead, generalizing the multi-WU `[wip]` convention to all non-user-facing changes. Also corrects CHL-2's `0.13.1` version bump (an earlier `[ci]`-only entry with nothing user-facing) back to `0.13.0`, and updates `release_gate.py` so a deliberate version-decrease correction like this one no longer fails CI.

### Added

- [ci] #100: New "Android scenarios" workflow (`.github/workflows/scenarios-android.yml`) runs the Android-tagged Maestro suite on an API 36 `google_apis` emulator for PRs and `main` pushes touching app paths, plus `workflow_dispatch`. It is informational, not a required check. It publishes a per-flow "Android scenario flows" check, a run-summary table (`scripts/ci/scenarios_report.py`) and a README badge updated from `main` only, and on failure it dumps logcat and the host `dmesg`. Follow-ups: CheL-115 (speed, ~20 min per run) and CheL-116 (item text truncated at a space, seen in CI).
- [meta] #100: Debrief. FEATURE.md now requires reporting and alerting CI steps to be verified against a failing run; `debrief` commits onto an already-open feature-branch PR; `plan` no longer lists ship-owned `CHANGELOG.md`/`BACKLOG.md` as changed files.
- [wip] #92 (WU2): New `draft-release-notes` skill drafts plain-language `[user]` "What's New"/"What to Test" CHANGELOG bullets for a PR, self-checked against a jargon/tone/promotional-language checklist; wired inline into `ship`.

### Changed

- [ci] CHL-2: Fastlane's `beta` lane now auto-assigns the "Testers" TestFlight group on upload, instead of requiring it to be assigned manually in App Store Connect after every build.
- [meta] #87: `shared/i18n/` is now the `@checklister/i18n` npm-workspace package (`packages/i18n/`), with an ESLint-enforced import boundary preventing it from ever depending back on app code (`src/`/`App.tsx`); the one dependency it previously had on the host's analytics module now crosses via a caller-supplied callback prop instead. No behavior change.
- [test] #34: Local iOS Maestro scenarios now capture and restore a "golden" app-data snapshot (`npm run scenarios:snapshot:ios`) before every suite run, so completed-run history (and any future persistent scenario-owned record) can never accumulate across repeated runs — no product/`src/` change, and a failed run's on-device state is left untouched for diagnosis rather than cleared. Android isolation and CI integration are tracked separately (#97, #100).

## [0.13.0] — 2026-09-24 (PR #86 merged)

### Added

- [wip] #80 (WU1): Localization infrastructure — `react-native-localize`, a typed in-house `src/shared/i18n/` module (OS preferred-locale resolution, hand-written CLDR plural rules for en/de/fr/ru, `{{param}}` interpolation, locale-aware date formatting), `I18nProvider`/`useI18n()` mounted at the app root, and the `app_language_resolved` analytics event. English only; no visible change yet.
- [wip] #80 (WU2): Extracted every UI-facing string (screen titles, button/field labels, alerts, empty states, the checklist item-count and run-history plurals, and history dates) into `src/shared/i18n/locales/en.ts`, wired through `t()`/`formatDateTime()` in place of hardcoded literals. English only; no visible change yet.
- [wip] #80 (WU3): Added German, French and Russian translations (`src/shared/i18n/locales/{de,fr,ru}.ts`), extended `SUPPORTED_LANGUAGES` to all four languages, a locale-integrity test guarding key parity/placeholders/plural coverage against `en.ts`, and translated integration scenarios for the localized screens. The UI now actually renders in the OS-preferred language; the native per-app language switch, localized display name and layout hardening land in WU4.
- [user] #80 (WU4): CheckLister now speaks German, French and Russian. Change the language for CheckLister only from iOS Settings → CheckLister → Language, or Android 13+'s per-app language setting — there is no in-app language switch. The Home Screen / launcher name follows suit ("CheckLister" in English, German and French; "ЧекЛистер" in Russian). `CFBundleLocalizations`/`res/xml/locales_config.xml` declare the four supported languages to the OS, a Jest drift test keeps them in sync with `SUPPORTED_LANGUAGES`, and Android's `MainActivity` now handles a language change itself (`locale|layoutDirection` in `configChanges`) instead of restarting, so an in-progress run or a pending externally-requested checklist selection survives it.

## [0.12.0] — 2026-09-24 (PR #79 merged)

### Added

- [app] GH-67: Full App Store/Play Store-ready icon set for iOS (all `AppIcon` slots incl. 1024×1024 marketing icon) and Android (adaptive icon with themed/monochrome layer, plus legacy square/round fallbacks), generated from a single `assets/icon/icon.svg` master via `scripts/generate_icons.py`.
- [meta] CheL-61: Recorded the manual iOS release-pipeline verification run's results (success, blocked only by the now-fixed missing app icons) and a `release_gate.py` comment-parsing bug found and fixed during it.
- [user] CheL-70: Night mode — CheckLister now follows the OS-level light/dark appearance setting across every screen (checklists, runs, run history, external-run picker) and the navigation chrome, with no in-app toggle. Adds a custom launch/splash screen showing the app icon's glyph on a theme-matched background, replacing the platform default.
- [ci] CheL-72: The `ios-build` PR-validation job now compiles with `-configuration Debug` instead of `Release`, caches the CocoaPods spec repo alongside `ios/Pods`, and is skipped entirely when a PR touches no native/app-relevant paths (`ios/`, `android/`, `package.json`, `package-lock.json`, `App.tsx`, `index.js`, `patches/**`).
- [user] CheL-77: Dark-appearance iOS Home Screen icon variant, fixing the white flash the OS's own launch icon-zoom transition showed in dark mode.
- [ci] Fastlane's `beta` lane now builds TestFlight's "What to Test" notes automatically from this section's `[user]`/`[app]`-tagged bullets, instead of leaving testers with no build notes.

## [0.11.0] — 2026-09-23 (PR #64 merged)

### Added

- [app] First version.
- [wip] CheL-61 (WU1): GitHub Actions PR-validation workflow — lint, typecheck, unit tests, script contract tests, workflow-YAML lint, and an unsigned iOS simulator build run on every pull request.
- [wip] CheL-61 (WU2): Real App Store Connect bundle identifier (`com.checklister.checklisterApp`) replacing the React Native template id, plus manual Release signing configuration (team, certificate, provisioning profile) so the app is addressable for signed builds.
- [ci] CheL-61 (WU3): Release gate (`scripts/ci/release_gate.py`) plus a Fastlane-driven GitHub Actions workflow that archives a signed Release build and uploads it to TestFlight on every version-bumped, `[user]`/`[app]`-tagged merge to `main`. App Store submission and promotion remain fully manual.

## [0.10.5] — 2026-09-22 (PR #60 merged)

### Added

- [meta] CheL-31: Local Android emulator smoke test coverage, alongside a platform-tagging refactor of the existing iOS suite. Maestro flows now use `appId: ${APP_ID}` (interpolated per platform) instead of a hardcoded iOS bundle id, and every top-level flow declares a `tags:` list (`ios`/`android`) so each platform runner selects its own subset with `--include-tags`. New `scripts/scenarios-android.sh` (`npm run scenarios:android`) validates the target emulator and installed app before running the Android-tagged suite, with an `ANDROID_HOME`/`ANDROID_SDK_ROOT` `adb` fallback. New `run-exit-system-back-android.yaml` verifies the Android hardware/gesture system-back key during an active run behaves like the app Back button; empirically confirmed on a real `Pixel_5_API36` emulator that the predictive-back risk flagged in planning (targetSdk 36) does not bypass the existing confirmation dialog. `docs/SCENARIOS.md` documents both platforms' setup and a verified real-hardware baseline (3/3 Android runs x2, 13/13 iOS regression).

## [0.10.4] — 2026-09-22 (PR #58 merged)

### Added

- [meta] CheL-30: Local iOS smoke test coverage for checklist persistence across real app-process restarts — edits, reordering, item deletion, and an in-memory partial run correctly not being recovered all verified across three restarts. `ChecklistSummaryRow` now takes an optional `testID`, and `HomeScreen` sets it to `checklist-row-<title>`, needed because reopening a checklist by text selector is unreliable specifically right after a cold relaunch (documented in `docs/SCENARIOS.md`).

## [0.10.3] — 2026-09-22 (PR #57 merged)

### Added

- [meta] CheL-29: Local iOS smoke test coverage for real drag-to-reorder — dragging an item down two rows then back up via its real drag handle, and a run confirming the final template order carries over. `ItemRow`'s drag handle now exposes a row-scoped `drag-handle-<text>` testID, matching the existing per-row selector pattern. Documents two Maestro/`react-native-reanimated-dnd` constraints in `docs/SCENARIOS.md`: the `swipe` command only accepts point/percentage coordinates (no element selectors), and the library's pan gesture needs a slow (4s) synthetic swipe to activate at all.

## [0.10.2] — 2026-09-21 (PR #56 merged)

### Fixed

- [user] CheL-54: A checklist item's Save/Cancel buttons now respond on the first tap while its draft text field is still focused, instead of requiring a second tap. `react-native-reanimated-dnd`'s `Sortable` didn't expose `keyboardShouldPersistTaps`, so this patches the library (via `patch-package`) to accept and forward it, and sets it to `"handled"` on the checklist item list.

## [0.10.1] — 2026-09-21 (PR #55 merged)

### Added

- [meta] CheL-28: Local iOS smoke test coverage for checklist item editing — edit+save, edit+cancel, an ignored empty-text save, and a run reflecting the saved item text. `ItemRow`'s Edit/Delete buttons now expose row-scoped `edit-item-<text>`/`delete-item-<text>` testIDs, matching the home screen's existing per-row selector pattern. Discovered and tracked separately as CheL-54: item Save/Cancel need a second tap while the draft input is still focused.

## [0.10.0] — 2026-09-21 (PR #53 merged)

### Added

- [user] CheL-40: Another mobile app can now ask the user to pick one of their checklists through a `checklister://select` link and receive the chosen checklist's ID and name (or a cancellation) via callback URL. The picker never disturbs an active run — it opens above it, and cancelling returns to the run untouched.
- [app] Added a validated external-select contract sharing URL primitives with CheL-36's external-run contract via a new `shared/links` layer, an in-memory (never persisted) selection session, a read-only `ChecklistSelectScreen` picker with a shared `ChecklistSummaryRow`, and a generalized `ExternalLinkCoordinator` dispatching incoming URLs by verb (`run` or `select`). A `run` link preempts an open picker; a second `select` link re-points the picker instead of opening a duplicate. Android registers the `select` host alongside `run`.
- [test] Added Jest coverage for the select contract, session, delivery, screen, and coordinator dispatch (including run/select preemption races), plus three installed-app Maestro scenarios for select's invalid-callback, failed-delivery, and during-a-run flows.

## [0.9.2] — 2026-09-20 (PR #48)

### Fixed

- [user] CheL-46: Every icon-only action button (Add, Rename, Delete, Save, Cancel, Edit, Run history, Back) now has at least a 44×44pt touch target, up from an effective ~38×38pt, matching Apple HIG / Material minimum tap-target guidance.

## [0.9.1] — 2026-09-20 (PR #47)

### Fixed

- [user] CheL-45: The Run screen's "Back" button text now meets WCAG AA contrast (4.02:1 → 4.82:1) against the app background, via a new `colors.linkText` token reserved for text usage.

## [0.9.0] — 2026-09-20 (PR #42)

### Added

- [user] CheL-36: Another mobile app can now start a fresh run for a specific checklist through `checklister://run` and receive a completed, cancelled, or error result through its callback URL. External requests replace any active run, completed results include the saved run ID, and CheckLister explains invalid callbacks or failed returns.
- [app] Added validated external-run and callback contracts, replacement-safe run state, cold-start and foreground coordination, privacy-safe analytics, native iOS and Android URL handoff modules, and a public integration guide in `docs/EXTERNAL_RUNS.md`.
- [test] Added Jest coverage and installed-app Maestro scenarios for valid, invalid, failed, replaced, completed, and cancelled external-run flows, including lifecycle race handling on both platforms.

## [0.8.0] — 2026-09-18 (PR #35)

### Added

- [user] CheL-5: Completed checklist runs now appear in newest-first history. The home screen opens history across all checklists, while a checklist opens its own filtered history; each entry preserves the checklist title, completion date, and item count captured for that exact run, even after the checklist changes or is deleted. History actions appear only when matching completed runs exist.
- [app] Added immutable `RunHistoryEntry` snapshots, an AsyncStorage-backed `RunRepository`, global and filtered history screens, persistence failure recovery, load/write race protection, analytics, and Jest plus Maestro coverage. Also established `CODE_STYLE.md` and strengthened planning guidance with soft PR/WU size checkpoints during the ticket debrief.

## [0.7.1] — 2026-09-18 (PR #27)

### Added

- [meta] CheL-26: Local iOS scenario automation with Maestro for checklist-run completion, Back/Cancel/Discard, and native swipe confirmation. `npm run scenarios:ios -- <UDID>` validates the selected simulator and installed app, preserves failure status, and saves diagnostic artifacts. Includes isolated fixtures, a precise cleanup selector, runner checks, and setup instructions in `docs/SCENARIOS.md`.
- [meta] Recorded the CheL-26 debrief. Broader scenario-policy changes remain separate in CheL-32 / draft PR #33; additional scenario coverage is tracked in CheL-28–CheL-31.

## [0.7.0] — 2026-09-18 (PR #25 merged)

### Added

- [user] CheL-4: You can now start a run of a checklist — a fresh, independent snapshot of its items, all unchecked. Check items off from the run screen (this never affects the checklist template itself), then finish with "Complete the checklist", enabled once every item is checked. Leaving the run screen before completion (back button or swipe gesture) prompts an "Are you sure?" confirmation; confirming discards the run and returns to the checklist, cancelling keeps your progress. A "Start run" button on the checklist screen is the entry point (disabled for an empty checklist).
- [app] Domain: `src/features/runs/domain/models.ts` (`ChecklistRun`, `RunItem`, `startRun`, `toggleRunItem`, `isRunComplete`, `completeRun`, `checkedCount`). State: `useRuns` (`src/features/runs/useRuns.tsx`) — in-memory only, single active run, no repository or persistence yet (a discarded or unfinished run cannot be recovered; that's by design — see `docs/PRODUCT_SPEC.md` Feature 4). UI: `RunScreen.tsx` + `RunItemRow` component, wired into `RootNavigator` as the `Run` route; `ChecklistDetailScreen` gained the "Start run" button. The exit-confirmation lock uses React Navigation's `usePreventRemove` hook — a manual `beforeRemove` listener can't safely block the iOS swipe-back gesture (it pops the native screen as part of the gesture animation itself, independent of JS), so `usePreventRemove` was used instead, since it disables the native gesture at the native level while a run is active and incomplete. Fires `run_started`, `screen_checklist_run`, `run_item_toggled`, and `run_completed` analytics.

## [0.6.0] — 2026-09-18 (PR #21 merged)

### Changed

- [user] CheL-20: Removed the sections feature. A checklist's items are now always shown as one flat list — there is no more grouping into named sections, no section chip picker when adding an item, and no way to create, reorder, or delete a section. Reordering items by dragging them is unchanged.
- [app] Domain: removed `Section`, `Item.sectionId`, `Checklist.sections`, `normalizeChecklist`, `moveSection`, `resolveSectionDrop`, `Row`, and `buildRows` (`domain/models.ts`); `moveItem`/`createItem` simplified to plain flat-list signatures. State: `useChecklists` drops `addSection`/`deleteSection`/`moveSection`. UI: `ChecklistDetailScreen` renders `checklist.items` directly through `Sortable`; deleted `ui/components/SectionHeader.tsx`. Analytics: removed `section_added`, `section_reordered`, and `item_moved_to_section` events, and `item_reordered`'s `section_id` property. Data: `AsyncStorageChecklistRepository`'s migration now also strips any legacy `sectionId`/`sections` fields on read and no longer carries them forward on re-save.

## [0.5.0] — 2026-09-17 (PR #17 merged)

### Changed

- [user] CheL-14: The app's visual design is now consistent, modern, and lightweight — a light blue-ish color scheme replaces the previous white/gray/black look, the navigation header background matches the screen body with a flat back button (no more rounded bubble), item rows and section headers use an opaque background matching the rest of the screen (the item being dragged during reorder no longer lets the list behind it show through), and every text-only action button (Add, Edit, Delete, Rename, Save, Cancel, "New section") is now an icon button.
- [app] Added `src/shared/theme/colors.ts` (the app's single color-token source) and `src/shared/ui/IconButton.tsx` (shared icon-only action button, backed by the new `react-native-vector-icons` dependency). Applied across `HomeScreen`, `ChecklistDetailScreen`, `ItemRow`, `SectionHeader`, and `RootNavigator`. A custom drag "lift" shadow effect was attempted but reverted after it was found to freeze the drag-to-reorder gesture (calling `setState` from the `Sortable` component's `onDragStart` mid-gesture); the opaque-background fix is unaffected since it does not depend on drag state.

## [0.4.0] — 2026-09-17 (PR #16 merged)

### Changed

- [user] CheL-15: A checklist is now a reusable template only — you can no longer check items off (or "Clear checked") directly on the checklist itself; that's reserved for a checklist run once runs ship. The home screen now shows a plain item count (e.g. "7 items") instead of "X of Y left".
- [app] Domain: removed `Item.checked` and `countUnchecked` (`domain/models.ts`). State: removed `toggleItem`/`clearCheckedItems` from `useChecklists`. UI: `ItemRow` and `ChecklistDetailScreen` drop the toggle/clear-checked affordances; `HomeScreen` renders a plain item count. Data: `AsyncStorageChecklistRepository`'s migration now strips any legacy `checked` field on read. Analytics: removed `item_toggled` and `checked_items_cleared`.

## [0.3.0] — 2026-09-17 (PR #12 merged)

### Added

- [user] CheL-3: You can now organize a checklist into named sections, and reorder items and sections by dragging them, right from the checklist detail screen. A chip picker above the "New item" input lets you add a new item straight into any section. Sections can also be deleted (with confirmation), returning their items to the default section.
- [app] Domain: `Section`, `Item.sectionId`, `Checklist.sections`, `normalizeChecklist`, `buildRows`, `moveItem`/`moveSection`/`resolveItemDrop`/`resolveSectionDrop` ordering helpers, and storage-read migration/normalization (`domain/models.ts`). State: `useChecklists` gains `addSection`, `deleteSection`, `moveItem`, `moveSection`, and a sectioned `addItem`. UI: `ChecklistDetailScreen` renders `buildRows(checklist)` through `react-native-reanimated-dnd`'s `Sortable`/`SortableItem`/`SortableItem.Handle`, with extracted `ui/components/ItemRow.tsx` and new `ui/components/SectionHeader.tsx` handling drag handles. Fires all four approved analytics events (`item_reordered`, `item_moved_to_section`, `section_reordered`, `section_added`); `AnalyticsProperties` now allows `null` values.

## [0.2.0] — 2026-09-17 (PR #7 merged)

### Added

- [user] You can now add, check off/uncheck, edit, and delete items on a checklist. Checked items stay visible with a strikethrough style, and a "Clear checked" action removes them all in one tap once you're done with a list.
- [app] Extended `useChecklists` with item-CRUD methods (`addItem`/`toggleItem`/`editItem`/`deleteItem`/`clearCheckedItems`) and the `ChecklistDetailScreen` UI, plus item-related analytics events and an updated `AnalyticsService.logScreenView` signature that accepts properties.

## [0.1.0] — 2026-09-17 (PR #6 merged)

### Added

- [user] You can now create, rename, and delete checklists from the home screen, with a running count of how many items are left to check off once a checklist has items.
- [app] Added the checklists feature's domain/data/state/ui layers (`Checklist`/`Item` models, an AsyncStorage-backed repository, and a `useChecklists` hook) and wired up React Navigation between the home screen and a checklist detail screen.
