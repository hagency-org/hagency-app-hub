#!/usr/bin/env python3
"""Stage selected GitHub-attested OctoSense releases for independent review."""
import argparse
import base64
from datetime import datetime, timezone
import hashlib
import json
from pathlib import Path
import re
import subprocess
import tempfile

from catalog_publish import Refused, SUBJECT, require, safe_path

UPSTREAM = 'https://github.com/OctoSense-org/OctoSense-App-Hub.git'


def verified(hub, path):
    receipt = json.loads(subprocess.check_output([hub, 'catalog-verify', path]))
    payload = base64.b64decode(json.loads(path.read_bytes())['catalog'], validate=True)
    require(hashlib.sha256(payload).hexdigest() == receipt['payload_sha256'], 'Catalog changed')
    return json.loads(payload)


def select(entries, requested):
    require(len(requested) == len(set(requested)), 'Duplicate request')
    for spec in requested:
        app, _, version = spec.partition('@')
        require(re.fullmatch(r'[a-z0-9][a-z0-9.-]*', app), 'Invalid app ID')
        matches = [e for e in entries if e['manifest']['id'] == app
                   and (not version or e['manifest']['version'] == version)
                   and e['status']['state'] == 'offered']
        require(matches, f'No offered release for {spec}')
        # The upstream native verifier enforces increasing versions per GitHub app.
        entry = matches[-1]
        require(entry['manifest']['integrity'].get('github'), 'GitHub publisher proof required')
        yield entry


def stage(args, work):
    repo = Path.cwd()
    source = args.source or work/'upstream'
    if not args.source:
        subprocess.run(['git', 'clone', '--depth=1', '--no-checkout', '--filter=blob:none',
                        '--branch=main', UPSTREAM, source], check=True)

    def git(*options):
        return subprocess.check_output(['git', '-C', source, *options])

    revision = git('rev-parse', 'HEAD').decode().strip()
    upstream = work/'catalog-v2.json'
    upstream.write_bytes(git('show', revision + ':catalog-v2.json'))
    catalog = verified(args.upstream_hub, upstream)
    base = repo/'catalog-v2.json'
    if base.exists():
        target = verified(args.hub, base)
        options = ['--base', base]
    else:
        require(args.name == 'launch', 'Missing Hagency base')
        target = {'schema': 1, 'sequence': 0, 'entries': []}
        options = ['--genesis']
    target['sequence'] += 1
    target['published'] = datetime.now(timezone.utc).date().isoformat()
    out = work/'candidate'
    out.mkdir()
    chosen = []
    for entry in select(catalog['entries'], args.apps):
        manifest = entry['manifest']
        name = manifest['id'] + '-' + manifest['version']
        require(re.fullmatch(r'[a-z0-9][a-zA-Z0-9.+-]*', name), 'Invalid app version')
        bundle = 'artifacts/' + name + '.bundle'
        require(bundle == entry['artifact'], 'Noncanonical artifact path')
        index = 'index/' + name + '.json'
        # Read blobs by immutable revision, without checkout filters or symlinks.
        for line in git('ls-tree', '-rz', revision, '--', index, bundle, bundle+'.pack.json').split(b'\0'):
            if not line:
                continue
            info, relative = line.decode().split('\t', 1)
            mode, kind, oid = info.split()
            require(kind == 'blob' and mode in ('100644', '100755'), 'Links and special files refused')
            dest = out/safe_path(relative)
            dest.parent.mkdir(parents=True, exist_ok=True)
            with dest.open('xb') as stream:
                stream.write(git('cat-file', 'blob', oid))
        require(json.loads((out/index).read_bytes()) == entry, 'Index differs from verified catalog')
        target['entries'].append(entry)
        chosen.append(name)
    (out/'catalog.json').write_text(json.dumps(target, ensure_ascii=False, indent=2)+'\n')
    receipt = json.loads(subprocess.check_output([args.hub, 'catalog-prepare', *options,
        '--candidate', out/'catalog.json', '--artifact-root', out, '--out', work/SUBJECT]))
    record = {'upstream': UPSTREAM, 'commit': revision, 'sequence': catalog['sequence'],
              'published': catalog['published'], 'selected': chosen, 'receipt': receipt}
    (out/'source.json').write_text(json.dumps(record, indent=2)+'\n')
    destination = repo/'catalog-candidates'/args.name
    require(not destination.exists() and not destination.is_symlink(), 'Candidate already exists')
    destination.parent.mkdir(exist_ok=True)
    out.rename(destination)
    print(json.dumps(record, indent=2))


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('name', help='New candidate name')
    parser.add_argument('apps', nargs='+', help='app.id or app.id@version')
    parser.add_argument('--hub', type=Path, default=Path('target/release/hub'))
    parser.add_argument('--upstream-hub', type=Path, required=True,
                        help='Independently trusted OctoSense hub binary for source verification')
    parser.add_argument('--source', type=Path, help='Use HEAD of an existing upstream Git checkout')
    args = parser.parse_args()
    require(re.fullmatch('[a-z0-9][a-z0-9-]{0,63}', args.name), 'Invalid candidate name')
    with tempfile.TemporaryDirectory(dir='.') as work:
        stage(args, Path(work))


if __name__ == '__main__':
    try:
        main()
    except (Refused, subprocess.CalledProcessError, OSError, ValueError, KeyError) as error:
        raise SystemExit(str(error)) from None
