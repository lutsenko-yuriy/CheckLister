# CheL-175: Adopt the YAB /prepare-release release flow

## Notes

## Debrief summary

### 2026-12-20

**What went well**
- Owner's verdict: it went well, nothing to improve.
- One atomic work unit: the CI trigger, the `/ship` change and the CHANGELOG opt-in landed in a single PR, so no merged state could stall releases (the risk named in the brief).
- Dry-run tags (`vX.Y.Z-dryrun.N`) let the real workflow file be exercised on the PR branch without an upload. One positive and one negative run gave live evidence that the check both passes and fails.
- The review round found a real gap (a `v*` tag on any commit could reach the signing secrets), and the fix, a main-ancestry check, was verified live before merge.

**What was hard or surprising** (agent observations, not raised by the owner)
- Syncing with base `none` produced 56 conflicts. The first sync had no `.yab-synced`, so every shared file counted as a conflict.
- Keeping the project's own release flow in that sync left 9 template tests failing, so they were skipped until this ticket un-skipped them. A deliberate "not adopted" decision in a sync needs a follow-up ticket.
- A subagent told to write nothing (the calibrate run) applied the approved changes itself. The plan subagent followed the same instruction correctly.
- A dry-run tag's run shows up on the PR as a failing check, even when the failure is the intended negative test.

**What to change**
- None requested by the owner.
- Open follow-up for the owner: restrict the `testflight` environment's deployment tags to `v*` in the repo settings.
- Open follow-up: the first real `/prepare-release` still has to run in QA to prove the whole path end to end.
