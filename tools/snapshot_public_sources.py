"""Snapshot project text, rejecting private material and preserving exact bytes."""
import argparse
import hashlib
import json
import os
from pathlib import Path
import re
import zipfile

SUFFIXES={'.py','.md','.json','.jsonl','.yaml','.yml','.toml','.sh','.txt','.csv','.tsv','.sig','.pub','.svg','.html','.cpp','.h','.c','.rs'}
SKIP_DIRS={'staging','models','derivative_models','qwen38','gemma_dense','nvfp4-toolchain',
           '.git','.codex','.claude','site-packages','node_modules','__pycache__',
           '.venv','venv','publishing-venv','tools','uv_cache','runtime','main_runtime',
           'nodeB_libs','vllm-qualified-stack-mcSeTH','claude_4bit_scratch',
           'release-verified-v2','kernels','report-render-final'}
PRIVATE_NAMES={'reviewer.key','artifact_a.key','allocation_key.json','keys.json',
               'side-chat-source-extracts.json','claude-project-message-extracts.json',
               'codex-thread-inventory.json'}
PRIVATE=re.compile(rb'-----BEGIN (?:RSA |EC |OPENSSH |ENCRYPTED )?PRIVATE KEY-----|'
    rb'gh[pousr]_[A-Za-z0-9_]{30,}|github_pat_[A-Za-z0-9_]{30,}|'
    rb'X-(?:Goog|Amz)-(?:Signature|Credential)=|'
    rb'(?i:Bearer) [A-Za-z0-9_.-]{30,}|'
    rb'"(?:access_token|refresh_token|client_secret)"\s*:\s*"[^"\s]{20,}"')


def build(roots, output):
    output=Path(output).resolve()
    if output.exists():raise FileExistsError(output)
    output.parent.mkdir(parents=True,exist_ok=True)
    records={};excluded=[];seen={}
    with zipfile.ZipFile(output,'x',zipfile.ZIP_DEFLATED,compresslevel=6,allowZip64=True) as z:
        for alias,root in roots.items():
            root=Path(root).resolve()
            if not root.is_dir():raise FileNotFoundError(root)
            for directory,dirs,files in os.walk(root,followlinks=False):
                dirs[:]=sorted(d for d in dirs if d not in SKIP_DIRS and not (Path(directory)/d).is_symlink())
                for name in sorted(files):
                    path=Path(directory)/name;relative=path.relative_to(root)
                    if path.is_symlink() or path.suffix.lower() not in SUFFIXES:continue
                    if name in PRIVATE_NAMES or name.startswith('.env'):
                        excluded.append({'root':alias,'path':str(relative),'reason':'private-key/session material'});continue
                    # Raw slide/provider responses may contain signed media URLs.
                    if 'output' in relative.parts and (name.startswith('raw-') or name.endswith('.pdf.b64')):
                        excluded.append({'root':alias,'path':str(relative),'reason':'raw provider/session response'});continue
                    before=path.stat();data=path.read_bytes();after=path.stat()
                    if (before.st_size,before.st_mtime_ns)!=(after.st_size,after.st_mtime_ns):
                        raise ValueError('Source changed during snapshot: '+str(path))
                    if PRIVATE.search(data):
                        excluded.append({'root':alias,'path':str(relative),'reason':'credential or signed-URL marker'});continue
                    digest=hashlib.sha256(data).hexdigest();member=alias+'/'+relative.as_posix()
                    # Deduplicate equal historical source copies without losing
                    # any original path or byte hash in the inventory.
                    payload=seen.get(digest)
                    if payload is None:
                        payload='objects/'+digest;seen[digest]=payload;z.writestr(payload,data)
                    records[member]={'sha256':digest,'bytes':len(data),'payload':payload,
                                     'mode':before.st_mode & 0o777,'mtime_ns':before.st_mtime_ns}
        z.writestr('MANIFEST.json',json.dumps({'files':records,
            'scope':'Exact public project text/source snapshots. Private material, models, runtime installations, symlinks and large binary captures are not included.'},sort_keys=True,indent=2))
    receipt={'archive':output.name,'bytes':output.stat().st_size,
             'sha256':hashlib.file_digest(output.open('rb'),'sha256').hexdigest(),
             'source_files':len(records),'unique_payloads':len(seen),
             'logical_source_bytes':sum(r['bytes'] for r in records.values()),
             'excluded_private_count':len(excluded),'roots':roots,
             'scope':'Snapshot only. No files deleted. Not a backup of excluded/binary data.'}
    output.with_suffix('.receipt.json').write_text(json.dumps(receipt,indent=2)+'\n')
    # This exclusion inventory remains local because its purpose is to keep
    # private session/key records out of the public repository.
    output.with_suffix('.private-exclusions.json').write_text(json.dumps(excluded,indent=2)+'\n')
    print(json.dumps(receipt),flush=True)


if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('--roots',type=Path,required=True);p.add_argument('--output',type=Path,required=True)
    a=p.parse_args();build(json.loads(a.roots.read_text()),a.output)
