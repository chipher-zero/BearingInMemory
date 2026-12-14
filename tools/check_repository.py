#!/usr/bin/env python3
"""Check supplied immutable evidence and local Markdown navigation.

Uses only the Python standard library. Dataset manifests retain execution
settings; results/integrity.json indexes the distributed evidence.
"""
from hashlib import sha256
import json
from pathlib import Path
import re
from urllib.parse import unquote

ROOT = Path(__file__).resolve().parents[1]


def main():
    manifest = json.loads((ROOT/'results/integrity.json').read_text())
    for relative, expected in manifest['files'].items():
        path = ROOT/relative
        assert path.is_file(), f'Missing retained asset: {relative}'
        assert sha256(path.read_bytes()).hexdigest() == expected, f'Changed retained asset: {relative}'
    snapshot = json.loads((ROOT/'docs/reproduction_manifest.json').read_text())
    for relative, expected in snapshot['files'].items():
        path = ROOT/relative
        assert path.is_file(), f'Missing reproduction file: {relative}'
        assert sha256(path.read_bytes()).hexdigest() == expected, f'Changed reproduction file: {relative}'
    files = [ROOT/'README.md']
    for folder in ('docs','hardware','models','verification','results','reports','studies','applications'):
        files.extend((ROOT/folder).rglob('*.md'))
    errors = []
    links = 0
    for path in files:
        for _, raw in re.findall(r'\[([^\]]*)\]\(([^)]+)\)', path.read_text()):
            target = raw.split('#',1)[0].strip('<>')
            if not target or re.match(r'[A-Za-z][\w+.-]*:',target):
                continue
            resolved = (path.parent/unquote(target)).resolve()
            if not resolved.is_relative_to(ROOT):
                errors.append(f'{path.relative_to(ROOT)}: link outside repository: {raw}')
                continue
            links += 1
            if not resolved.exists():
                errors.append(f'{path.relative_to(ROOT)}: {raw}')
    assert not errors, 'Broken local links:\n'+'\n'.join(errors)
    print(f'PASS: {len(manifest["files"])} retained asset hashes; {links} local links in {len(files)} Markdown files.')


if __name__ == '__main__':
    main()
