"""Assemble one optional study archive from the verified files in its Drive folder."""
import argparse
import hashlib
import json
import os
from pathlib import Path
import tempfile


def restore_archive(index_path, destination=None):
    index_path = Path(index_path)
    index = json.loads(index_path.read_bytes())
    target = Path(destination) if destination is not None else index_path.parent / index["filename"]
    if Path(index["filename"]).name != index["filename"] or not index["pieces"]:
        raise ValueError("Invalid release index")
    if target.exists():
        with target.open("rb") as f:
            if hashlib.file_digest(f,"sha256").hexdigest()==index["sha256"]:
                return target
        raise FileExistsError(f"Another file exists at {target}")
    seen=set()
    overall=hashlib.sha256()
    with tempfile.NamedTemporaryFile(mode="wb",dir=target.parent,delete=False) as tmp:
        staged=Path(tmp.name)
        try:
            for part in index["pieces"]:
                name=part["name"]
                if Path(name).name!=name or name in seen:
                    raise ValueError("Invalid or duplicated release part")
                seen.add(name)
                part_hash=hashlib.sha256();size=0
                with (index_path.parent/name).open("rb") as f:
                    while chunk:=f.read(4*1024*1024):
                        tmp.write(chunk);part_hash.update(chunk);overall.update(chunk);size+=len(chunk)
                if size!=part["bytes"] or part_hash.hexdigest()!=part["sha256"]:
                    raise ValueError(f"Part failed its published hash: {name}")
            if overall.hexdigest()!=index["sha256"]:
                raise ValueError("Assembled archive differs from published hash")
            tmp.flush();os.fsync(tmp.fileno())
            os.link(staged,target)
        finally:
            staged.unlink(missing_ok=True)
    return target


if __name__=="__main__":
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("index",type=Path)
    parser.add_argument("--output",type=Path)
    args=parser.parse_args()
    print(restore_archive(args.index,args.output))
