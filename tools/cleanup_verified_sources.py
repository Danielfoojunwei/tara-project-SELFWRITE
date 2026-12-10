"""Remove only unchanged project files covered by a verified GitHub snapshot.

Models, runtimes, private material, symlinks and uncovered files are protected.
The original project directories are never recursively removed.
"""
import argparse
from collections import Counter
import hashlib
import json
import os
from pathlib import Path, PurePosixPath
import stat
import time

PROTECTED={'staging','models','derivative_models','qwen38','gemma_dense','nvfp4-toolchain',
           '.git','.codex','.claude','site-packages','node_modules','__pycache__',
           '.venv','venv','publishing-venv','tools','uv_cache','runtime','main_runtime',
           'nodeB_libs','vllm-qualified-stack-mcSeTH','claude_4bit_scratch',
           'release-verified-v2','kernels'}
PRIVATE_NAMES={'reviewer.key','artifact_a.key','allocation_key.json','keys.json',
               'side-chat-source-extracts.json','claude-project-message-extracts.json',
               'codex-thread-inventory.json'}


def sha(path):
    with Path(path).open('rb') as stream:return hashlib.file_digest(stream,'sha256').hexdigest()


def active_paths(roots):
    opened=set();busy=set()
    for process in Path('/proc').iterdir():
        if not process.name.isdigit() or int(process.name)==os.getpid():continue
        try:args=[s.decode(errors='replace') for s in (process/'cmdline').read_bytes().split(b'\0') if s]
        except (PermissionError,FileNotFoundError,ProcessLookupError):continue
        for value in args:
            if not value.startswith('/'):continue
            for alias,root in roots.items():
                if value==str(root) or value.startswith(str(root)+'/'):busy.add(alias)
        try:
            for handle in (process/'fd').iterdir():
                try:value=os.readlink(handle)
                except (PermissionError,FileNotFoundError,ProcessLookupError):continue
                if value.startswith('/'):opened.add(value.removesuffix(' (deleted)'))
        except (PermissionError,FileNotFoundError,ProcessLookupError):continue
    return opened,busy


def run(manifest_path,roots_path,gate_path,output,execute):
    manifest=json.loads(manifest_path.read_text())['files'];roots={k:Path(v) for k,v in json.loads(roots_path.read_text()).items()}
    gate=json.loads(gate_path.read_text())
    if not gate['all_committed_files_match_sha256'] or not gate['all_remote_parts_and_assembled_archives_verified']:
        raise ValueError('Actual independent remote verification is required')
    if sha(manifest_path)!=gate['source_manifest_sha256']:
        raise ValueError('Cleanup manifest differs from verified remote archive')
    for alias,root in roots.items():
        if not root.is_absolute() or not root.is_dir() or root.is_symlink() or root.resolve()!=root:
            raise ValueError('Root must be an existing exact nonsymlink path: '+alias)
    output.mkdir(parents=True,exist_ok=False)
    opened,busy=active_paths(roots);counts=Counter();logical=0;blocks=0
    journal=output/'journal.jsonl'
    with journal.open('x') as log:
        for name,record in manifest.items():
            relative=PurePosixPath(name);alias=relative.parts[0]
            if alias not in roots or relative.is_absolute() or '..' in relative.parts or '\\' in name:
                raise ValueError('Source path is outside the fixed project roots')
            local_parts=relative.parts[1:];path=roots[alias].joinpath(*local_parts)
            verdict=None
            if alias in busy:verdict='retained_active_root'
            elif any(s in PROTECTED for s in local_parts) or path.name in PRIVATE_NAMES or path.suffix in {'.key','.pem'}:
                verdict='retained_protected'
            elif str(path) in opened:verdict='retained_open_file'
            elif path.is_symlink() or path.resolve()!=path:verdict='retained_symlink_or_redirect'
            elif not path.exists():verdict='already_absent'
            if verdict:
                counts[verdict]+=1;continue
            try:
                fd=os.open(path,os.O_RDONLY|os.O_NOFOLLOW)
                with os.fdopen(fd,'rb') as stream:
                    before=os.fstat(stream.fileno())
                    if not stat.S_ISREG(before.st_mode):counts['retained_nonregular']+=1;continue
                    digest=hashlib.file_digest(stream,'sha256').hexdigest();after=os.fstat(stream.fileno())
                current=path.stat(follow_symlinks=False)
                identity=lambda s:(s.st_dev,s.st_ino,s.st_size,s.st_mtime_ns)
                if identity(before)!=identity(after) or identity(after)!=identity(current):
                    counts['retained_changed_during_check']+=1;continue
                if digest!=record['sha256'] or current.st_size!=record['bytes']:
                    counts['retained_changed_since_snapshot']+=1;continue
                if execute:
                    path.unlink();counts['deleted']+=1;logical+=current.st_size
                    if current.st_nlink==1:blocks+=current.st_blocks*512
                    log.write(json.dumps({'path':name,'sha256':digest,'bytes':current.st_size,'deleted_at':time.time()})+'\n')
                    if counts['deleted']%100==0:log.flush();os.fsync(log.fileno())
                else:counts['eligible']+=1;logical+=current.st_size
            except (PermissionError,FileNotFoundError,OSError) as error:
                counts['retained_filesystem_error']+=1
                log.write(json.dumps({'path':name,'retained_error':type(error).__name__})+'\n')
        log.flush();os.fsync(log.fileno())
    receipt={'status':'REMOVED_ONLY_VERIFIED_FILES' if execute else 'READ_ONLY_CLEANUP_PLAN',
             'commit':gate['commit'],'counts':dict(counts),'logical_bytes':logical,
             'previous_allocated_bytes_with_last_link_removed':blocks,
             'busy_roots':sorted(busy),'roots_recursively_removed':False,
             'models_runtimes_private_and_unbacked_files_removed':False,
             'scope':'Per-file removal only after current bytes match the independently recovered GitHub snapshot.'}
    (output/'receipt.json').write_text(json.dumps(receipt,indent=2)+'\n')
    print(json.dumps(receipt),flush=True)


if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__)
    for name in ['manifest','roots','gate','output']:p.add_argument('--'+name,type=Path,required=True)
    p.add_argument('--execute',action='store_true');a=p.parse_args()
    run(a.manifest,a.roots,a.gate,a.output,a.execute)
