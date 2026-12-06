from pathlib import Path
import subprocess,shutil,json,hashlib,gzip,datetime,re,os
A=Path('/build/mi-linux/approved-di-rebuild-20261105');B=A/'dispatch-compat-20261105/busybox-portable';W=A/'media-bundle-cache-repair-20261105'
def h(p):
 with p.open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
def run(args,**kw):return subprocess.run(args,check=True,**kw)
def save(n,x):(W/n).write_text(json.dumps(x,indent=2)+'\n')
run(['python3',str(W/'package-adapter.py')],stdout=(W/'packaging.log').open('w'))
# Preserve predecessor and all failed assemblies. New tree only, no native writes.
T=W/'iso-tree';shutil.copytree(B/'iso-tree',T,symlinks=True)
proof=json.loads((W/'derivative-provenance.json').read_text());old=json.loads((B/'effective-installer-media.json').read_text());rows=[];changed=['base-installer','live-installer','apt-setup-udeb']
for v in old:
 v=dict(v);m=next((a for a in proof if a['package']==v['package']),None)
 if m:
  (T/v['path']).unlink();rel=str(Path(v['path']).parent/Path(m['derivative_path']).name);shutil.copy2(m['derivative_path'],T/rel);v.update(path=rel,version=m['derivative_version'],sha256=m['derivative_sha256'])
 rows.append(v)
assert len(rows)==len({v['package'] for v in rows})==260
idx=subprocess.check_output(['apt-ftparchive','packages','pool-udeb/main'],cwd=T);Q=T/'dists/trixie/main/debian-installer/binary-amd64';(Q/'Packages').write_bytes(idx);(Q/'Packages.gz').write_bytes(gzip.compress(idx,mtime=0))
assert len(idx.decode().strip().split('\n\n'))==260
for e in idx.decode().strip().split('\n\n'):
 v=dict(l.split(': ',1) for l in e.splitlines() if ': ' in l and not l.startswith(' '));m=next(x for x in rows if x['package']==v['Package']);assert (v['SHA256'],v['Version'],v['Filename'])==(m['sha256'],m['version'],m['path'])
save('effective-installer-media.json',rows)
x=(B/'test-all-components.py').read_text().replace("W=A/'dispatch-compat-20261105/busybox-portable'","W=A/'media-bundle-cache-repair-20261105'");(W/'test-all-components.py').write_text(x);run(['python3',str(W/'test-all-components.py')],stdout=(W/'all260-extraction.log').open('w'))
release=T/'dists/trixie/Release';text=release.read_text().split('MD5Sum:')[0]
for algo,title in [('md5','MD5Sum'),('sha1','SHA1'),('sha256','SHA256'),('sha512','SHA512')]:
 text+=title+':\n'
 for p in sorted((T/'dists/trixie/main').rglob('Packages*')):text+=f' {hashlib.new(algo,p.read_bytes()).hexdigest()} {p.stat().st_size:16d} {p.relative_to(release.parent)}\n'
release.write_text(text)
fs=T/'live/filesystem.squashfs';assert h(fs)=='665d3a34fd6a496554ba230a239d814f39b6d7f77a42613b3304b08ef0bec5f4' and fs.stat().st_size==2345213952
files=[]
for p in T.rglob('*'):
 rel=str(p.relative_to(T))
 if p.is_file() and not p.is_symlink() and rel not in ['sha256sum.txt','isolinux/isolinux.bin','isolinux/boot.cat']:files.append((rel,h(p)))
(T/'sha256sum.txt').write_text(''.join(f'{sha}  ./{rel}\n' for rel,sha in sorted(files)))
def inventory(root):return {str(p.relative_to(root)):('link:'+os.readlink(p) if p.is_symlink() else h(p)) for p in root.rglob('*') if p.is_file() or p.is_symlink()}
before=inventory(B/'iso-tree');after=inventory(T);delta={p:{'v2b':before.get(p),'v3':after.get(p)} for p in sorted(set(before)|set(after)) if before.get(p)!=after.get(p)};save('full-tree-binary-diff.json',delta)
allowed={'dists/trixie/Release','dists/trixie/main/debian-installer/binary-amd64/Packages','dists/trixie/main/debian-installer/binary-amd64/Packages.gz','sha256sum.txt'}|{v['path'] for v in rows if v['package'] in changed}|{v['path'] for v in old if v['package'] in changed};assert set(delta)<=allowed
prior=B/'mi-linux-founder-graphical-private-v2b-20261105.iso';assert h(prior)=='6e97ac67d80a33bdc9ff42aa8442953c7a4fc970e47783c1d9f5309d3d70c2b5'
iso=W/'mi-linux-founder-graphical-private-v3-20261105.iso';assert not iso.exists();removals=[]
for v in old:
 if v['package'] in changed:removals+=['-rm','/'+v['path'],'--']
run(['xorriso','-indev',str(prior),'-outdev',str(iso)]+removals+['-map',str(T),'/', '-boot_image','any','replay','-volid','MI-Linux-Founder','-commit','-end'],stdout=(W/'assembly.log').open('w'),stderr=subprocess.STDOUT)
X=W/'independent-iso-extract';run(['xorriso','-osirrox','on','-indev',str(iso),'-extract','/',str(X)],stdout=(W/'extraction.log').open('w'),stderr=subprocess.STDOUT);run(['sha256sum','--quiet','-c','sha256sum.txt'],cwd=X,stdout=(W/'payload-checksums.log').open('w'))
tx=inventory(T);xx=inventory(X);assert xx.keys()==tx.keys()
for rel,digest in tx.items():
 if rel not in ['isolinux/isolinux.bin','isolinux/boot.cat']:assert xx[rel]==digest,rel
assert len(list((X/'pool-udeb').rglob('*.udeb')))==260
assert h(X/'live/filesystem.squashfs')==h(fs)
for v in rows:assert h(X/v['path'])==v['sha256']
# Repeat all260 extraction from actual ISO bytes, not preauthoring tree.
shutil.rmtree(W/'every-indexed-component-extraction');shutil.rmtree(W/'all-indexed-controls');x=x.replace("M=W/'iso-tree'","M=W/'independent-iso-extract'");(W/'test-actual-iso-components.py').write_text(x);run(['python3',str(W/'test-actual-iso-components.py')],stdout=(W/'actual-iso-all260-extraction.log').open('w'))
boot=subprocess.check_output(['xorriso','-indev',str(iso),'-report_el_torito','plain'],stderr=subprocess.STDOUT,text=True);(W/'el-torito.txt').write_text(boot);assert 'UEFI' in boot and 'BIOS' in boot
sha=h(iso);(W/'SHA256SUMS').write_text(sha+'  '+iso.name+'\n');save('construction-completion.json',{'pass':True,'iso':str(iso),'sha256':sha,'bytes':iso.stat().st_size,'filesystem_sha256':h(fs),'filesystem_bytes':fs.stat().st_size,'components':260,'protected_paths':8,'modified_derivative_packages':3,'private_revision':4,'v2b_unchanged':h(prior),'real_install_acceptance':'PENDING; no VM authorized or run','synchronous_APT':'UNVERIFIED; not changed','publication_allowed':False})
# Keep original58 detailed results, run again after packaging.
env=dict(os.environ,PATH=str(W/'busybox-bin')+':/usr/sbin:/usr/bin:/sbin:/bin');run(['/usr/bin/python3',str(W/'regression.py')],env=env,stdout=(W/'busybox-regression-final.log').open('w'))
print('FINAL_V3_STATIC_PASS',sha,flush=True)
