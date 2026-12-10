"""Remove operational handoffs/session material from a public source snapshot."""
from pathlib import Path
import argparse
import hashlib
import json
import zipfile


def review(source,target):
    if target.exists():raise FileExistsError(target)
    with zipfile.ZipFile(source) as incoming, zipfile.ZipFile(target,'x',zipfile.ZIP_DEFLATED,compresslevel=6) as outgoing:
        manifest=json.loads(incoming.read('MANIFEST.json'))
        keep={};removed=[]
        for name,row in manifest['files'].items():
            base=Path(name).name.lower()
            if base.startswith(('handoff','session_','session-')) or 'side-chat' in base or 'thread-inventory' in base or 'project-message-extract' in base:
                removed.append(name)
            else:keep[name]=row
        needed={r['payload']:r for r in keep.values()}
        for name,row in sorted(needed.items()):
            data=incoming.read(name)
            if hashlib.sha256(data).hexdigest()!=row['sha256'] or len(data)!=row['bytes']:
                raise ValueError('Snapshot differs: '+name)
            outgoing.writestr(name,data)
        manifest['files']=keep
        manifest['additional_review']='Operational handoffs and private session extracts excluded; unused deduplicated payloads removed too.'
        outgoing.writestr('MANIFEST.json',json.dumps(manifest,sort_keys=True,indent=2))
    receipt={'archive':target.name,'bytes':target.stat().st_size,
             'sha256':hashlib.file_digest(target.open('rb'),'sha256').hexdigest(),
             'source_files':len(keep),'unique_payloads':len(needed),
             'additional_private_files_removed':len(removed),
             'scope':'Public source snapshot only; no deletion or full-binary-backup claim.'}
    target.with_suffix('.receipt.json').write_text(json.dumps(receipt,indent=2)+'\n')
    target.with_suffix('.private-exclusions.json').write_text(json.dumps(removed,indent=2)+'\n')
    print(json.dumps(receipt),flush=True)


if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__);p.add_argument('source',type=Path);p.add_argument('target',type=Path)
    a=p.parse_args();review(a.source,a.target)
