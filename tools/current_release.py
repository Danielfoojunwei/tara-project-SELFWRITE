"""Verify or extract the current measured-data release without running a model.

The archive manifest checks integrity, not independent authenticity. Its model
manifest also has the original custodian signature; compare that public key's
fingerprint through an independent channel before relying on its identity.
"""
import argparse
import hashlib
import json
import os
from pathlib import Path, PurePosixPath
import shutil
import tempfile
import zipfile


def file_sha(path):
    with Path(path).open('rb') as stream:
        return hashlib.file_digest(stream, 'sha256').hexdigest()


def safe_name(name):
    value = PurePosixPath(name)
    if not name or value.is_absolute() or '..' in value.parts or '\\' in name:
        raise ValueError('Unsafe archive member: ' + name)
    return value


def audit(archive, expected_sha=None):
    archive = Path(archive)
    digest = file_sha(archive)
    if expected_sha is not None and digest != expected_sha:
        raise ValueError('Archive differs from the supplied external digest')
    with zipfile.ZipFile(archive) as source:
        names = source.namelist()
        if len(names) != len(set(names)):
            raise ValueError('Duplicate archive members')
        manifest = json.loads(source.read('MANIFEST.json'))
        if set(names) != set(manifest) | {'MANIFEST.json'}:
            raise ValueError('Archive inventory differs from its manifest')
        for name, record in manifest.items():
            safe_name(name)
            with source.open(name) as stream:
                actual_sha = hashlib.file_digest(stream, 'sha256').hexdigest()
            if source.getinfo(name).file_size != record['bytes'] or actual_sha != record['sha256']:
                raise ValueError('Release member differs: ' + name)
        replay = []
        for node in ['A', 'B']:
            prefix = 'native-replay/node-' + node + '/'
            internal = json.loads(source.read(prefix + 'manifest.json'))
            for name, entry in internal['files'].items():
                actual = manifest[prefix + name]
                if any(actual[k] != entry[k] for k in ['bytes', 'sha256']):
                    raise ValueError('Nested replay inventory differs: ' + name)
            receipt = json.loads(source.read('native-replay/verified/node-' + node + '/replay-comparison.json'))
            rows = receipt['comparisons']
            checks = ['input_ids_equal', 'generated_ids_equal', 'public_equal', 'seed_equal']
            if receipt['status'] != 'EXACT_REPLAY' or not receipt['passed'] or not rows:
                raise ValueError('Selected technical replay is not exact')
            if not all(all(row[k] is True for k in checks) for row in rows):
                raise ValueError('Selected technical replay has a failed comparison')
            replay.append({'node': node, 'matched_rows': len(rows)})
    return {'status': 'VERIFIED_ARCHIVED_DATA', 'archive_sha256': digest,
            'files': len(manifest), 'selected_native_replay_receipts': replay,
            'scope': 'Integrity of released records. No new inference, no independent study replication.'}


def extract(archive, destination, expected_sha=None):
    receipt = audit(archive, expected_sha)
    destination = Path(destination).resolve()
    if destination.exists():
        raise FileExistsError('Choose a fresh extraction directory')
    destination.parent.mkdir(parents=True, exist_ok=True)
    with tempfile.TemporaryDirectory(prefix='selfwrite-release-', dir=destination.parent) as temporary:
        staging = Path(temporary) / 'release'
        staging.mkdir()
        with zipfile.ZipFile(archive) as source:
            for name in source.namelist():
                member = staging / str(safe_name(name))
                member.parent.mkdir(parents=True, exist_ok=True)
                with source.open(name) as incoming, member.open('xb') as outgoing:
                    shutil.copyfileobj(incoming, outgoing)
        os.rename(staging, destination)
    return {**receipt, 'extracted_to': str(destination)}


def verify_model(manifest_path, snapshot):
    manifest_path, snapshot = Path(manifest_path), Path(snapshot).resolve()
    manifest = json.loads(manifest_path.read_text())
    for record in manifest['files']:
        relative = safe_name(record['path'])
        path = snapshot / str(relative)
        if not path.is_file() or path.stat().st_size != record['bytes'] or file_sha(path) != record['sha256']:
            raise ValueError('Checkpoint file missing or differs: ' + record['path'])
    if (snapshot / 'asset_manifest.json').read_bytes() != manifest_path.read_bytes():
        raise ValueError('Snapshot manifest differs from the released original')
    return {'status': 'EXACT_CHECKPOINT_FILES_VERIFIED', 'files': len(manifest['files']),
            'model': manifest['model']['checkpoint'], 'revision': manifest['model']['revision_sha'],
            'manifest_sha256': file_sha(manifest_path), 'inference_performed': False}


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    modes = parser.add_subparsers(dest='mode', required=True)
    for name in ['audit', 'extract']:
        mode = modes.add_parser(name)
        mode.add_argument('archive', type=Path)
        mode.add_argument('--sha256')
        if name == 'extract':
            mode.add_argument('destination', type=Path)
    model = modes.add_parser('model')
    model.add_argument('manifest', type=Path)
    model.add_argument('snapshot', type=Path)
    args = parser.parse_args()
    if args.mode == 'model':
        result = verify_model(args.manifest, args.snapshot)
    elif args.mode == 'extract':
        result = extract(args.archive, args.destination, args.sha256)
    else:
        result = audit(args.archive, args.sha256)
    print(json.dumps(result, indent=2))
