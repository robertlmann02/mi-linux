from pathlib import Path
import json,hashlib,subprocess,tarfile,io,os,datetime,fcntl,shutil
A=Path('/build/mi-linux/approved-di-rebuild-20261105');W=A/'media-bundle-cache-repair-20261105';B=A/'dispatch-compat-20261105/busybox-portable';F=A/'finalize-recovery-20261105';X=W/'independent-iso-extract';C=F/'extracted-new-squashfs'
def h(p):
 with p.open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
def save(n,x):(W/n).write_text(json.dumps(x,indent=2)+'\n')
# Fresh complete independent hashes, no copied prior success flags.
paths={'v3':W/'mi-linux-founder-graphical-private-v3-20261105.iso','v2b':B/'mi-linux-founder-graphical-private-v2b-20261105.iso','v1':F/'mi-linux-founder-approved-graphical-private-20261105.iso','filesystem_original':F/'approved-source-filesystem.squashfs','filesystem_v3_iso':X/'live/filesystem.squashfs'}
orig=json.loads((A/'original-iso-immutability.json').read_text());paths['original_d960']=Path(orig['path'])
expected={'v3':'1545c0b7c03884c025f06903c7a7729fbf0beeb5348970b81ac64e834703bc6b','v2b':'6e97ac67d80a33bdc9ff42aa8442953c7a4fc970e47783c1d9f5309d3d70c2b5','v1':'277c56e63d578325ce87fb7558ac9e45bf1c1456132eb9545c906e70d36cd8b6','filesystem_original':'665d3a34fd6a496554ba230a239d814f39b6d7f77a42613b3304b08ef0bec5f4','filesystem_v3_iso':'665d3a34fd6a496554ba230a239d814f39b6d7f77a42613b3304b08ef0bec5f4','original_d960':orig['sha256']}
checks={}
for name,p in paths.items():
 sha=h(p);assert sha==expected[name],name;checks[name]={'path':str(p),'sha256':sha,'bytes':p.stat().st_size}
# Source package/architecture/canonical45 remain the validated filesystem's bytes.
canonical=json.loads((F/'canonical-final-check.json').read_text())['files'];assert len(canonical)==45
for rel,sha in canonical.items():assert h(X/'mi-founder-sources'/rel)==sha and h(C/rel)==sha
assert h(X/'mi-founder-sources/SHA256SUMS')=='f69399c455b729dc29369ea70a0d22a261909206f9ae20da22729b8969e09e27'
assert (C/'var/lib/dpkg/arch').read_text()=='amd64\ni386\n' and not (C/'etc/apt/sources.list').exists()
status=(C/'var/lib/dpkg/status').read_text();packages=[]
for s in status.split('\n\n'):
 v={l.split(': ',1)[0]:l.split(': ',1)[1] for l in s.splitlines() if ': ' in l and not l.startswith(' ')}
 if v.get('Status')=='install ok installed':packages.append((v['Package'],v['Version'],v.get('Architecture')))
assert len(packages)==1774
save('unchanged-source-package-map.json',sorted(packages))
# Exact whole derivative contents+ownership+mode delta against v2b (not only stock).
def tarinv(p,arg):
 b=subprocess.check_output(['dpkg-deb',arg,str(p)]);d={}
 with tarfile.open(fileobj=io.BytesIO(b)) as tf:
  for t in tf:
   if t.isdir():continue
   d[t.name.removeprefix('./')]={'type':t.type.decode(),'mode':oct(t.mode),'uid':t.uid,'gid':t.gid,'link':t.linkname,'sha256':hashlib.sha256(tf.extractfile(t).read()).hexdigest() if t.isfile() else None}
 return d
prior={v['package']:v for v in json.loads((B/'effective-installer-media.json').read_text())};derivatives=json.loads((W/'derivative-provenance.json').read_text());deltas=[]
allowed={'base-installer':{'usr/lib/mi-founder-source-cache','usr/lib/mi-founder-sources','usr/lib/finish-install.d/05mi-founder-sources','usr/lib/finish-install.d/94zz-mi-founder-sources'},'live-installer':set(),'apt-setup-udeb':{'usr/bin/apt-setup'}}
for row in derivatives:
 pkg=row['package'];old=B/'independent-iso-extract'/prior[pkg]['path'];new=Path(row['derivative_path']);res={}
 for arg in ['--fsys-tarfile','--ctrl-tarfile']:
  a=tarinv(old,arg);b=tarinv(new,arg);diff={k:{'before':a.get(k),'after':b.get(k)} for k in sorted(set(a)|set(b)) if a.get(k)!=b.get(k)}
  accept=allowed[pkg] if arg=='--fsys-tarfile' else {'control','postinst'} if pkg=='live-installer' else {'control'}
  assert set(diff)<=accept,(pkg,arg,set(diff)-accept)
  for v in b.values():assert v['uid']==v['gid']==0
  res[arg]=diff
 deltas.append({'package':pkg,'v2b_to_v3':res})
save('whole-derivative-v2b-to-v3-diff.json',deltas)
with (W/'v2b-to-v3-runtime.patch').open('w') as out:
 subprocess.run(['diff','-ruN',str(B/'replacement'),str(W/'replacement')],stdout=out,check=False)
for source,head in [(A/'source','bd188be0fbf11b58d822dfebf20fe5743bacfbf6'),(Path(orig['path']).parent/'source','b8b81d411964188b170d4c213fddec240b939761')]:
 cmd=['git','-c','safe.directory='+str(source),'-C',str(source)];assert subprocess.check_output(cmd+['rev-parse','HEAD'],text=True).strip()==head
 assert not subprocess.check_output(cmd+['diff','HEAD','--exit-code'])
# No QEMU or work left active. No VM was launched by any repair script.
q=subprocess.run(['pgrep','-a','qemu-system'],capture_output=True,text=True);assert q.returncode==1,q.stdout
mounts=[l for l in Path('/proc/self/mountinfo').read_text().splitlines() if str(W) in l];assert not mounts
save('final-independent-verification.json',{'pass':True,'fresh_full_file_hashes':checks,'canonical45':True,'manifest_pin_unchanged':True,'source_packages':len(packages),'source_arch':'amd64+i386','source_top_absent':True,'source_policy59_locks':'inherited validated unchanged filesystem, no new installed-target acceptance','derivative_full_contents_delta_restricted':True,'source_git_tracked_unchanged':True,'qemu_processes':[],'repair_mounts':mounts,'vm_boots_this_repair':0,'real_install_acceptance':False,'synchronous_before_every_APT':'UNVERIFIED; not repaired','publication_allowed':False,'completed_at':datetime.datetime.now(datetime.timezone.utc).isoformat()})
# Archive only public policy/code/provenance, never case private disks or credentials.
source_archive=W/'mi-founder-source-cache-private-v3-source.tar.gz'
with tarfile.open(source_archive,'w:gz') as tf:
 for n in ['replacement','bundle','runtime-acceptance-manifest.json','derivative-provenance.json','v2b-to-v3-runtime.patch','package-adapter.py','construction-acceptance.py','prepare-cache-repair.py','source-cache-input.sh','cache-additional-tests.py','fixture-cache-validator.sh','original-helper.sh','busybox','REPORT.md','tests.py','regression.py','exact-runtime-tests.py','assemble.py','finalize.py']:
  if (W/n).exists():tf.add(W/n,arcname=n)
save('source-archive.json',{'path':str(source_archive),'bytes':source_archive.stat().st_size,'sha256':h(source_archive),'private_unsigned':True})
print('INDEPENDENT_IMMUTABILITY_DELTA_PASS',checks['v3'])
