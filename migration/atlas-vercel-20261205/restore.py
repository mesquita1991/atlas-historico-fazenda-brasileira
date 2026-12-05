#!/usr/bin/env python3
"""Verify every archived raw blob and restore one deployment only if all its files match."""
import argparse, hashlib, json, pathlib, sys
base=pathlib.Path(__file__).resolve().parent
m=json.loads((base/"manifest.json").read_text(encoding="utf-8"))
p=argparse.ArgumentParser()
p.add_argument("--deployment")
p.add_argument("--output",type=pathlib.Path)
a=p.parse_args()
all_uids={f["uid"] for f in m["files"]}
def valid(uid):
    if uid not in all_uids or len(uid)!=40 or any(c not in "0123456789abcdef" for c in uid): return False
    b=base/"blobs"/uid
    return b.is_file() and hashlib.sha1(b.read_bytes()).hexdigest()==uid
ok={uid for uid in all_uids if valid(uid)}
print(f"Verified: {len(ok)}/{len(all_uids)}")
for d in m["deployments"]:
    miss=[f["path"] for f in d["files"] if f["uid"] not in ok]
    print(d["id"], "READY" if not miss else "BLOCKED",len(miss),"missing")
if not a.deployment:
    sys.exit(0 if ok==all_uids else 2)
if a.output is None: p.error("--output is required with --deployment")
d=next((d for d in m["deployments"] if d["id"]==a.deployment),None)
if not d: p.error("unknown deployment")
if any(f["uid"] not in ok for f in d["files"]): sys.exit("Incomplete backup; restore aborted without writing files.")
out=a.output.resolve()
if out.exists(): sys.exit("Output must be a new directory.")
for f in d["files"]:
    rel=pathlib.PurePosixPath(f["path"])
    if rel.is_absolute() or ".." in rel.parts: sys.exit("Unsafe source path.")
out.mkdir(parents=True)
for f in d["files"]:
    dest=out/f["path"]
    dest.parent.mkdir(parents=True,exist_ok=True)
    dest.write_bytes((base/"blobs"/f["uid"]).read_bytes())
    assert hashlib.sha1(dest.read_bytes()).hexdigest()==f["uid"]
print("Restored and verified",d["id"])
