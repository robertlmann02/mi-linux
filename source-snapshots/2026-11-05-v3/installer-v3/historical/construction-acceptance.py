#!/usr/bin/env python3
"""Read-only construction gate; never install or execute target files.
Usage: construction-acceptance.py EXTRACTED_INSTALLER_ROOT MEDIA_POLICY_BUNDLE
It pins required marker/helper/guards/modes so missing opt-in cannot silently pass.
"""
from pathlib import Path
import sys,json,hashlib
W=Path(__file__).resolve().parent
root,bundle=map(Path,sys.argv[1:])
manifest=json.loads((W/'runtime-acceptance-manifest.json').read_text())
errors=[]
for rel,v in manifest.items():
    f=root/rel
    if f.is_symlink() or not f.is_file(): errors.append(rel+': absent/nonregular');continue
    if hashlib.sha256(f.read_bytes()).hexdigest()!=v['sha256']:errors.append(rel+': hash mismatch')
    if format(f.stat().st_mode&0o777,'04o')!=v['mode']:errors.append(rel+': mode mismatch')
pin='f69399c455b729dc29369ea70a0d22a261909206f9ae20da22729b8969e09e27'
f=bundle/'SHA256SUMS'
if not f.is_file() or hashlib.sha256(f.read_bytes()).hexdigest()!=pin:errors.append('bundle manifest hash mismatch')
else:
    for line in f.read_text().splitlines():
        digest,rel=line.split('  ',1);q=bundle/rel
        if q.is_symlink() or not q.is_file() or hashlib.sha256(q.read_bytes()).hexdigest()!=digest:errors.append('bundle: '+rel)
print(json.dumps({'pass':not errors,'required_runtime_files':len(manifest),'errors':errors},indent=2))
sys.exit(bool(errors))
