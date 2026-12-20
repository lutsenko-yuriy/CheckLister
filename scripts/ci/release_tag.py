#!/usr/bin/env python3
"""Resolve the pushed release tag for the iOS release workflow (CheL-175).

`/prepare-release` commits the release, tags `vX.Y.Z` and pushes; pushing the tag
starts .github/workflows/release-ios.yml. This script is its `resolve` job: it
accepts only `vX.Y.Z` (a release) or `vX.Y.Z-dryrun.N` (a rehearsal that skips the
upload), requires X.Y.Z to equal package.json's version, requires the numbered
heading in docs/CHANGELOG.md, and, for a real release, that the tagged commit is
on origin/main (a tag pushed on any other commit must not reach the signing
secrets). Any failure exits 1 with a one-line reason, so a wrong tag stops before
a build rather than silently doing nothing.
"""
import json
import os
from pathlib import Path
import re
import subprocess
import sys

CHANGELOG_TOOL = Path(__file__).resolve().parents[1] / 'changelog' / 'changelog.py'
TAG_RE = re.compile(r'^v(\d+\.\d+\.\d+)(-dryrun\.\d+)?$')
NUMBER_RE = re.compile(r'^(0|[1-9]\d*)\.(0|[1-9]\d*)\.(0|[1-9]\d*)$')


class ReleaseTagError(Exception):
    """A tag or repository state that must not start a release."""


def parse_tag(ref_name):
    """(version, dry_run) for `vX.Y.Z` or `vX.Y.Z-dryrun.N`; anything else is an error."""
    match = TAG_RE.match(ref_name)
    if not match or not NUMBER_RE.match(match.group(1)):
        raise ReleaseTagError(
            f'{ref_name!r} is not a release tag: expected vX.Y.Z or vX.Y.Z-dryrun.N'
        )
    return match.group(1), match.group(2) is not None


def check_release(version, package_json_text, changelog_path):
    """Raises ReleaseTagError unless the tag's version matches package.json and CHANGELOG."""
    try:
        package_version = json.loads(package_json_text)['version']
    except (json.JSONDecodeError, KeyError, TypeError) as exc:
        raise ReleaseTagError(f'could not read package.json version: {exc}') from exc
    if package_version != version:
        raise ReleaseTagError(
            f'tag version {version} differs from package.json version {package_version}'
        )
    result = subprocess.run(
        [sys.executable, '-I', str(CHANGELOG_TOOL), 'notes', str(changelog_path), version],
        capture_output=True, text=True,
    )
    if result.returncode != 0:
        raise ReleaseTagError(
            f'docs/CHANGELOG.md has no ## [{version}] section '
            f'({(result.stdout + result.stderr).strip() or "changelog.py notes failed"})'
        )


def require_on_main(repo_dir=None, main_ref='origin/main'):
    """Raises ReleaseTagError unless HEAD is `main_ref` or one of its ancestors."""
    result = subprocess.run(
        ['git', 'merge-base', '--is-ancestor', 'HEAD', main_ref],
        cwd=repo_dir, capture_output=True, text=True,
    )
    if result.returncode == 0:
        return
    if result.returncode == 1:
        raise ReleaseTagError(f'the tagged commit is not on main ({main_ref}): tag releases from main')
    raise ReleaseTagError(
        f'could not compare the tagged commit with {main_ref}: {result.stderr.strip() or "git failed"}'
    )


def main():
    try:
        if os.environ.get('GITHUB_REF_TYPE') != 'tag':
            raise ReleaseTagError('the release workflow must run on a tag ref, not a branch')
        version, dry_run = parse_tag(os.environ.get('GITHUB_REF_NAME', ''))
        check_release(version, Path('package.json').read_text(encoding='utf-8'),
                      Path('docs/CHANGELOG.md'))
        try:
            require_on_main()
        except ReleaseTagError as exc:
            if not dry_run:
                raise
            # A rehearsal may run from any commit; say what a real release would hit.
            print(f'::notice::dry run: {exc}')
    except (ReleaseTagError, OSError) as exc:
        print(f'release tag: {exc}', file=sys.stderr)
        return 1

    lines = [f'version={version}', f'dry_run={"true" if dry_run else "false"}']
    output_path = os.environ.get('GITHUB_OUTPUT')
    if output_path:
        with open(output_path, 'a', encoding='utf-8') as handle:
            handle.write('\n'.join(lines) + '\n')
    print('\n'.join(lines))
    return 0


if __name__ == '__main__':
    sys.exit(main())
