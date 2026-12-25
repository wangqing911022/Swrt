#!/usr/bin/env python3
'''Lightweight repository consistency checks for Swrt CI.'''

import pathlib
import sys

ROOT = pathlib.Path(__file__).resolve().parents[1]
PROFILES = [
    'fiberhome_hg5585f-cu',
    'znxt_zn504xg-d',
    'nokia_xg-040g-md-ubi',
]
REQUIRED_FILES = [
    'configs/an7581.config',
    'configs/release.config',
    'feeds.conf.default',
    '.github/workflows/release.yml',
    '.github/workflows/ci.yml',
    'README.md',
    'README_zh.md',
]


def main() -> int:
    errors = []

    for rel in REQUIRED_FILES:
        if not (ROOT / rel).is_file():
            errors.append(f'missing file: {rel}')
    if errors:
        print(*[f'ERROR: {e}' for e in errors], sep=chr(10))
        return 1

    workflow = (ROOT / '.github/workflows/release.yml').read_text(encoding='utf-8')
    readme = (ROOT / 'README.md').read_text(encoding='utf-8')
    readme_zh = (ROOT / 'README_zh.md').read_text(encoding='utf-8')

    for profile in PROFILES:
        if profile not in workflow:
            errors.append(f'release.yml does not reference profile {profile}')
        if f'`{profile}`' not in readme:
            errors.append(f'README.md does not document profile {profile}')
        if f'`{profile}`' not in readme_zh:
            errors.append(f'README_zh.md does not document profile {profile}')

    if 'workflow_dispatch' not in workflow or 'tag:' not in workflow:
        errors.append('release.yml must stay manually dispatchable with a tag input')

    if errors:
        print(*[f'ERROR: {e}' for e in errors], sep=chr(10))
        return 1

    print(f'ci_check: OK ({len(PROFILES)} profiles, {len(REQUIRED_FILES)} files)')
    return 0


if __name__ == '__main__':
    sys.exit(main())
