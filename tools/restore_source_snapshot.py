"""Restore a public source snapshot into a new directory and verify all bytes."""
import argparse
import hashlib
import json
import os
from pathlib import Path, PurePosixPath
import tempfile
import zipfile


def restore(archive, destination):
    destination=Path(destination).resolve()
    if destination.exists():raise FileExistsError('Choose a new directory')
    destination.parent.mkdir(parents=True,exist_ok=True)
    with zipfile.ZipFile(archive) as z, tempfile.TemporaryDirectory(dir=destination.parent,prefix='selfwrite-restore-') as temp:
        manifest=json.loads(z.read('MANIFEST.json'))['files']
        expected={r['payload'] for r in manifest.values()}|{'MANIFEST.json'}
        if set(z.namelist())!=expected or len(z.namelist())!=len(expected):
            raise ValueError('Unexpected or duplicate archive members')
        verified={}
        for record in manifest.values():
            payload=record['payload']
            if payload in verified:continue
            data=z.read(payload)
            if len(data)!=record['bytes'] or hashlib.sha256(data).hexdigest()!=record['sha256']:
                raise ValueError('Payload differs: '+payload)
            verified[payload]=data
        staging=Path(temp)/'source';staging.mkdir()
        for name,record in manifest.items():
            relative=PurePosixPath(name)
            if relative.is_absolute() or '..' in relative.parts or '\\' in name:
                raise ValueError('Unsafe source path')
            data=verified[record['payload']]
            if hashlib.sha256(data).hexdigest()!=record['sha256'] or len(data)!=record['bytes']:
                raise ValueError('Source record differs: '+name)
            target=staging/name;target.parent.mkdir(parents=True,exist_ok=True)
            target.write_bytes(data);target.chmod(record['mode'])
        os.rename(staging,destination)
    return {'status':'RESTORED_AND_VERIFIED','files':len(manifest),'destination':str(destination)}


if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('archive',type=Path);p.add_argument('destination',type=Path)
    a=p.parse_args();print(json.dumps(restore(a.archive,a.destination),indent=2))
